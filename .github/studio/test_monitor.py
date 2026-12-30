import json
import unittest
from unittest.mock import patch
import monitor as m


class Checks(unittest.TestCase):
    def setUp(self):
        self.game = json.loads(m.GAMES.read_text())[0]

    def test_idle(self):
        with patch.object(m, 'analyze') as model:
            m.apply(self.game, ['same'], {'same': 'anything'}, [])
            model.assert_not_called()

    def test_changed(self):
        with patch.object(m, 'analyze', return_value=dict(title='새로운 기능', major=True, summary='설명')) as model:
            m.apply(self.game, ['same'], {'new': 'HOBINARY_MAJOR: 기능 변경', 'same': 'old'}, [])
            model.assert_called_once_with(self.game, ['기능 변경'])
            self.assertEqual(self.game['updates'][0]['title'], '새로운 기능')

    def test_minor_changes(self):
        before = json.dumps(self.game)
        with patch.object(m, 'analyze') as model:
            m.apply(self.game, [], {'a': '아이콘 교체', 'b': '빌드 v0.2.39'}, [])
            model.assert_not_called()
        self.assertEqual(json.dumps(self.game), before)

    def test_private_candidate(self):
        config = json.loads(m.CONFIG.read_text())
        allowed = config['approved']
        repos = {key: slug for key, slug in allowed.items()}
        repos['unknown'] = 'candidate'
        def current(slug):
            key = next(k for k,v in allowed.items() if v == slug)
            return dict.fromkeys(config['seen'][key], 'unchanged'), []
        with patch.object(m, 'inventory', return_value=repos), patch.object(m, 'save'), \
             patch.object(m, 'snapshot', side_effect=current) as scan, patch.object(m, 'analyze') as ai, \
             patch.dict(m.os.environ, GITHUB_OUTPUT=m.os.devnull), patch.object(m.STATE.__class__, 'exists', return_value=False):
            m.run()
            self.assertEqual([call.args[0] for call in scan.call_args_list], list(allowed.values()))
            ai.assert_not_called()

    def test_release(self):
        info = dict(status='정식 출시', release='출시 완료')
        row = dict(draft=False, prerelease=True, body='HOBINARY_PUBLIC: '+json.dumps(info))
        with patch.object(m, 'analyze', return_value=None):
            before = self.game['status']
            m.apply(self.game, [], {'new':'빌드'}, [row])
            self.assertEqual(self.game['status'], before)
            row['prerelease'] = False
            m.apply(self.game, [], {'new':'빌드'}, [row])
            self.assertEqual(self.game['status'], info['status'])

    def test_output(self):
        with patch.object(m, 'infer', return_value={'title':'<script>', 'summary':'위험'}):
            with self.assertRaises(ValueError):
                m.analyze(self.game, ['게임 변경'])


if __name__ == '__main__':
    unittest.main()
