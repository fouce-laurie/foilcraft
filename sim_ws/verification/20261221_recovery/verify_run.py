"""Check a saved full mission independently, keeping shutdown faults separate."""
import json,hashlib,tarfile,sys
from pathlib import Path
D=Path(__file__).resolve().parent
def read(path):return json.loads(path.read_text())
def audit(name):
    folder=D/name
    case=next(folder.glob('[0-9][0-9]_*'))
    result=read(case/'result.json')
    args=read(folder/'arguments.json')
    manifest=read(folder/'source_manifest.json')
    seen=set()
    with tarfile.open(folder/'source_snapshot.tar.gz') as tar:
        for entry in tar:
            if entry.isfile():
                assert hashlib.sha256(tar.extractfile(entry).read()).hexdigest()==manifest[entry.name],entry.name
                seen.add(entry.name)
    assert seen==manifest.keys()
    def digest(path):
        matches=[h for k,h in manifest.items() if str(path)==k or str(path).endswith('/'+k)]
        assert len(matches)==1,path
        return matches[0]
    assert digest(args['controller_profile'])==result['controller_config_sha256']
    assert digest(args['nominal'])==result['nominal_sha256']
    assert digest(args['route'])==hashlib.sha256((D/'route_input.json').read_bytes()).hexdigest()
    assert read(case/'mission.json')['waypoints']==read(D/'route_input.json')
    ack=read(case/'registration_ack.json')
    assert ack['accepted'] and ack['mission_id']==result['name'] and not result['warm_start_fixture']
    history=read(D/(name+'_history.json'))
    assert history['start']==0 and history['max_step']<.020001
    summary=read(D/(name+'.json'))
    assert history['end']>=summary['end']-1e-6
    sequence=[];invalid=[];first_s2=summary['s2'];count=0
    for row in map(json.loads,(case/'telemetry.jsonl').open()):
        count+=1
        ros=row['ros'];mode=(ros.get('mode') or {}).get('state')
        if not sequence or mode!=sequence[-1]:sequence.append(mode)
        if first_s2 is None or row['time']<first_s2:continue
        m=ros.get('mission') or {}
        if (mode,m.get('phase'),m.get('mission_id'),m.get('current_index'),m.get('total_waypoints'))!=('S2','T6',result['name'],2,2):
            invalid.append(row['time'])
    assert count==result['samples']
    log=(case/'stack.log').read_text(errors='replace')
    before,marker,after=log.partition('user interrupted with ctrl-c')
    def failed(text):return [line.split(' [pid')[0] for line in text.splitlines() if 'process has died' in line]
    complete=bool(result['outcome']=='mission_finished' and not invalid and summary.get('held_to_end')
        and 'S3' in sequence and summary['s4']<summary['s5']<summary['fold']<first_s2
        and 'S6' not in sequence and summary['window']>=max(10,args['terminal_observation'])
        and not failed(before) and history['pitch_deg']<=25 and history['roll_deg']<=25)
    data=dict(case=name,web_samples=count,sequence=sequence,files_verified=len(seen),required_s=args['terminal_observation'],
              invalid_terminal_rows=len(invalid),mission_pass=complete,run_deaths=failed(before),shutdown_marker=bool(marker),
              shutdown_deaths=failed(after),shutdown_external_exception='ExternalShutdownException' in after,
              launch_returncode=result.get('launch_returncode'))
    print(json.dumps(data,ensure_ascii=False))
    (folder/'audit.json').write_text(json.dumps(data,indent=2))
    return complete and not data["shutdown_deaths"] and data["launch_returncode"] in (None,0)
if __name__=='__main__':
    results=[audit(n) for n in sys.argv[1:]]
    if not all(results):sys.exit(1)
