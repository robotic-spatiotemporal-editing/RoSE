"""Run a selected LIBERO experiment or a scheduled training lane."""
import argparse,datetime,fcntl,json,os,shutil,subprocess,sys,time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];WORK=ROOT/'outputs/libero_paper_suite_20261104'

def stamp():return datetime.datetime.now().astimezone().isoformat()

def atomic(path,value):
    tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(value,indent=2));tmp.replace(path)

def main():
    p=argparse.ArgumentParser();p.add_argument('--gpu',choices=['0','1'],required=True)
    p.add_argument('--experiment', choices=['stpm','dp','dit','stc','ip_random','ip_refmix'],
                   help='Run one experiment on the selected GPU in a prepared local checkout')
    a=p.parse_args()
    clip = Path(os.environ.get('ROSE_CLIP_ROOT','/home/hebu/code/ManiSkill/pretrained/clip-vit-base-patch32')).resolve()
    WORK.mkdir(parents=True,exist_ok=True)
    lock=(WORK/f'lane{a.gpu}.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    if a.experiment:
        experiment_lock=(WORK/f'{a.experiment}.lock').open('a')
        fcntl.flock(experiment_lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    catalog=json.loads((HERE/'catalog.json').read_text())
    state={'gpu':a.gpu,'supervisor_pid':os.getpid(),'completed':[]}
    def status(value,stage,**kwargs):
        state.update(state=value,stage=stage,updated=stamp(),**kwargs);atomic(WORK/f'lane{a.gpu}.status.json',state)
    def run(name,command,extra=None):
        marker=WORK/f'{name}.done'
        if marker.exists():return
        required = 12000 if name=='stc' else (6000 if name.startswith('stpm_task') else 8000)
        while True:
            free = int(subprocess.check_output(['nvidia-smi','-i',a.gpu,'--query-gpu=memory.free','--format=csv,noheader,nounits'],text=True).strip())
            if free >= required:break
            status('WAITING',name+'_gpu_memory',free_mib=free,required_mib=required);time.sleep(30)
        env=dict(os.environ);env.update(CUDA_VISIBLE_DEVICES=a.gpu,MUJOCO_GL='egl',PYOPENGL_PLATFORM='egl',OMP_NUM_THREADS='2',MKL_NUM_THREADS='2',
          HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',WANDB_MODE='disabled',ROSE_MICROBATCH='1',LIBERO_CONFIG_PATH=os.environ.get('LIBERO_CONFIG_PATH',str(HERE/'libero_config')),LIBERO_ASSETS_PATH=os.environ.get('LIBERO_ASSETS_PATH',str(ROOT/'data/libero_paper_20261104/assets')))
        env.update(extra or {})
        with (WORK/f'{name}.log').open('a') as log:
            log.write(json.dumps({'time':stamp(),'argv':command,'extra':extra})+'\n');log.flush()
            proc=subprocess.Popen(command,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
            status('RUNNING',name,pid=proc.pid,argv=command)
            code=proc.wait()
        if code:raise RuntimeError(f'{name} failed with returncode={code}; inspect log before retry')
        atomic(marker,{'returncode':code,'completed':stamp(),'command':command});state['completed'].append(name)
    try:
        while not a.experiment and not all((WORK/f).exists() for f in ('MANISKILL_COMPLETE.json','DEPLOYMENT_READY.json')):
            status('WAITING','maniskill_and_validated_deployment');time.sleep(30)
        import pyarrow.parquet as pq
        records=[row for file in (ROOT/'data/libero_paper_20261104/refmix_train/meta/episodes').rglob('*.parquet') for row in pq.read_table(file).to_pylist()]
        jobs = catalog['lanes'][a.gpu]
        if a.experiment:
            jobs = [f'stpm_task{i}' for i in range(10)] if a.experiment=='stpm' else [a.experiment]
        for name in jobs:
            if name.startswith('stpm_task'):
                task=int(name.removeprefix('stpm_task'));episodes=sorted(int(r['episode_index']) for r in records if int(r['libero/task_id'])==task)
                cmd=[sys.executable,'-m','lerobot.scripts.lerobot_train_stpm','--dataset.repo_id','local/libero10_500_refmix_train','--dataset.root',str(ROOT/'data/libero_paper_20261104/refmix_train'),
                  '--episodes',json.dumps(episodes),'--output_dir',str(WORK/name),'--n_obs_steps','6','--frame_gap','2','--d_model','768','--n_layers','8','--n_heads','12',
                  '--steps','10000','--batch_size','32','--num_workers','2','--clip_encode_batch_size','16','--vision_ckpt',str(clip),'--require_cuda']
                if (WORK/name).exists() and not (WORK/f'{name}.done').exists():raise RuntimeError('Unfinished STPM requires explicit recovery/new output: '+name)
                run(name,cmd);continue
            while not all((WORK/f'stpm_task{i}.done').exists() for i in range(10)):
                if a.experiment:
                    raise RuntimeError('Run --experiment stpm first to train the ten progress models')
                status('WAITING','all10_stpm');time.sleep(30)
            config=HERE/'configs'/f'{name}.json'
            if a.experiment:
                payload=json.loads(config.read_text())
                payload['dataset']['root']=str(ROOT/'data/libero_paper_20261104/refmix_train')
                payload['output_dir']=str(WORK/name)
                policy=payload['policy']
                policy['language_tokenizer_name']=str(clip)
                if policy.get('mam_eval_dataset_root'):
                    policy['mam_eval_dataset_root']=str(ROOT/'data/libero_paper_20261104/refmix_eval')
                if policy.get('stpm_paths'):
                    policy['stpm_paths']={key:str(WORK/Path(path).name) for key,path in policy['stpm_paths'].items()}
                config=WORK/f'{name}.config.json'
                atomic(config,payload)
            if (WORK/name/'checkpoints/last/pretrained_model/train_config.json').exists():
                config=WORK/name/'checkpoints/last/pretrained_model/train_config.json'
                resume=True
            elif name=='ip_refmix':
                seed=WORK/'ip_refmix_resume_seed/090000'
                if not seed.exists():
                    source=WORK/'ip_random/checkpoints/090000'
                    if not (source/'training_state').is_dir():
                        raise FileNotFoundError(f'Complete IP pretraining through step 90000 first: {source}')
                    seed.parent.mkdir(parents=True,exist_ok=True)
                    with tempfile.TemporaryDirectory(dir=seed.parent) as staging:
                        copy=Path(staging)/seed.name
                        shutil.copytree(source,copy,copy_function=os.link)
                        payload=json.loads(config.read_text())
                        payload['resume']=True
                        atomic(copy/'pretrained_model/train_config.json',payload)
                        copy.rename(seed)
                config=seed/'pretrained_model/train_config.json';resume=True
            else:resume=False
            cmd=[sys.executable,str(HERE/'train.py'),'--config_path='+str(config)]
            if resume:cmd.append('--resume=true')
            run(name,cmd,{'ROSE_STOP_AT_STEP':'90000'} if name=='ip_random' else {})
            if name=='ip_random':continue
            checkpoints=WORK/name/'checkpoints'
            # Full100 audit of all retained checkpoints; each exact checkpoint counted once.
            for checkpoint in sorted(checkpoints.iterdir()):
                if checkpoint.name.isdigit() and (checkpoint/'pretrained_model').exists():
                    run(name+'_audit100_'+checkpoint.name,[sys.executable,str(HERE/'evaluate.py'),'--checkpoint',str(checkpoint/'pretrained_model'),'--output',str(WORK/name/'audit100'/f'{checkpoint.name}.json')])
        status('PIPELINE_DONE','await_metric_review')
    except Exception as exc:
        status('FAILED',state.get('stage'),error=repr(exc));raise

if __name__=='__main__':main()
