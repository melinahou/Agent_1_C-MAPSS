"""Read-only comparison of the approved R8 archive and the R9.3 replay archive.
Python 3.11+ standard library only. Never loads official test data or changes artifacts.
"""
import argparse
import hashlib
import io
import json
from pathlib import Path
import zipfile

FROZEN = 'fd004_frozen_draft/'
CV = 'CV_results/'
def sha(b):
    return hashlib.sha256(b).hexdigest()

def canonical_config(obj):
    # Preserve shared-object relationships while replacing runtime-specific IDs.
    ids = {}
    def visit(x):
        if isinstance(x, dict):
            result = {}
            for key, value in sorted(x.items()):
                if key == 'shared_object_id':
                    ids.setdefault(value, len(ids))
                    result[key] = ids[value]
                else:
                    result[key] = visit(value)
            return result
        if isinstance(x, list):
            return [visit(y) for y in x]
        return x
    return visit(obj)

def verify_manifest(z, path, expected_count=None):
    m = json.loads(z.read(FROZEN + path))
    if expected_count is not None:
        assert len(m) == expected_count
    for name, digest in m.items():
        assert sha(z.read(FROZEN + name)) == digest, name
    return m

def main(original, replay, output):
    original, replay, output = map(Path,(original,replay,output))
    if output.exists():
        raise FileExistsError('Refusing to overwrite an existing report.')
    with zipfile.ZipFile(original) as a, zipfile.ZipFile(replay) as b:
        assert a.testzip() is None and b.testzip() is None
        m1 = verify_manifest(a,'integrity_hashes.json',23)
        m2 = verify_manifest(b,'integrity_hashes.json',23)
        p1 = verify_manifest(a,'point_model_hashes.json')
        p2 = verify_manifest(b,'point_model_hashes.json')
        assert set(m1) == set(m2) and set(p1) == set(p2)
        assert set(a.namelist()) == set(b.namelist())
        comparisons = [{'file':k,'original_sha256':m1[k],'replay_sha256':m2[k],
                        'identical':m1[k]==m2[k]} for k in sorted(m1)]
        models = []
        for k in sorted(x for x in m1 if x.endswith('.keras')):
            with zipfile.ZipFile(io.BytesIO(a.read(FROZEN+k))) as x, zipfile.ZipFile(io.BytesIO(b.read(FROZEN+k))) as y:
                assert set(x.namelist()) == set(y.namelist()) == {'metadata.json','config.json','model.weights.h5'}
                w1,w2=x.read('model.weights.h5'),y.read('model.weights.h5')
                c1,c2=json.loads(x.read('config.json')),json.loads(y.read('config.json'))
                t1,t2=json.loads(x.read('metadata.json')),json.loads(y.read('metadata.json'))
                cfg1,cfg2=canonical_config(c1),canonical_config(c2)
                assert {k:v for k,v in t1.items() if k != 'date_saved'} == {k:v for k,v in t2.items() if k != 'date_saved'}
                models.append({'file':k,'keras_container_identical':m1[k]==m2[k],
                               'weights_original_sha256':sha(w1),'weights_replay_sha256':sha(w2),
                               'weights_byte_identical':w1==w2,
                               'config_raw_identical':c1==c2,
                               'config_canonical_identical':cfg1==cfg2,
                               'original_date_saved':t1.get('date_saved'),
                               'replay_date_saved':t2.get('date_saved')})
        cv = [{'file':k[len(CV):],'sha256_original':sha(a.read(k)),
               'sha256_replay':sha(b.read(k)),'identical':a.read(k)==b.read(k)}
              for k in sorted(a.namelist()) if k.startswith(CV) and not k.endswith('/')]
        figures = {}
        for ext in ('.png','.pdf','.svg'):
            f=[k for k in a.namelist() if k.startswith('figures/') and k.endswith(ext)]
            figures[ext]={'total':len(f),'byte_identical':sum(a.read(k)==b.read(k) for k in f)}
        unchanged = sum(x['identical'] for x in comparisons)
        different = [x['file'] for x in comparisons if not x['identical']]
        assert len(models)==6 and all(x['weights_byte_identical'] and x['config_canonical_identical'] for x in models)
        assert len(cv)==53 and all(x['identical'] for x in cv)
        assert unchanged==16 and set(different)=={x['file'] for x in models}|{'point_model_hashes.json'}
        assert figures['.png']['byte_identical']==8
        assert not json.loads(a.read(FROZEN+'run_metadata.json'))['official_test_accessed']
        assert not json.loads(b.read(FROZEN+'run_metadata.json'))['official_test_accessed']
        report={
            'original_archive':original.name,'replay_archive':replay.name,
            'original_manifest_sha256':sha(a.read(FROZEN+'integrity_hashes.json')),
            'replay_manifest_sha256':sha(b.read(FROZEN+'integrity_hashes.json')),
            'original_manifest_verified':len(m1),'replay_manifest_verified':len(m2),
            'point_manifest_entries_verified_original':len(p1),'point_manifest_entries_verified_replay':len(p2),
            'frozen_files_byte_identical':unchanged,'frozen_files_different':different,
            'model_weights_byte_identical':len(models),'canonically_identical_model_configs':len(models),
            'cv_results_byte_identical':len(cv),'figure_byte_comparisons':figures,
            'qhat':json.loads(a.read(FROZEN+'conformal.json'))['qhat'],
            'frozen_comparison':comparisons,'model_comparison':models,'cv_comparison':cv,
            'conclusion':'Exact reproduction of saved numerical results, H5 weights and canonical model configuration. Keras container hashes differ due to save metadata and runtime-specific shared object IDs; the point-model hash manifest consequently differs. Keep original approved artifacts unchanged. No official test evaluation.',
            'official_test_accessed':False,
        }
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print('Original and replay manifest integrity: 23/23, 23/23')
    print('Frozen files byte-identical: 16/23')
    print('H5 weights and canonical configurations identical: 6/6')
    print('CV results identical: 53/53')
    print('R9.3 numerical and model-state reproduction: PASSED; container hashes not all identical.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--original',required=True)
    p.add_argument('--replay',required=True)
    p.add_argument('--output',required=True)
    q=p.parse_args()
    main(q.original,q.replay,q.output)
