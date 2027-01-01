"""Check the offline script route, real example and bad drafts."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

from script_v2 import COLUMNS, markdown, render_rows
from skill_dashboard import DashboardStore

ROOT = Path(__file__).resolve().parent.parent
EXAMPLE = ROOT / 'references/script-v2-example.json'


class ScriptTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(EXAMPLE.read_text(encoding='utf-8'))

    def test_offline_and_canvas_are_separate(self):
        store = DashboardStore(ROOT)
        direct = store.plan('script-v2', [])
        self.assertEqual({m['id'] for m in direct['route']['modules']},
                         {'core', 'timing', 'sound', 'script-v2'})
        online = store.plan('script-v2', ['libtv'])
        self.assertIn('platform.libtv', online['requested'])

    def test_table_and_continuity(self):
        first, second = render_rows(self.plan)
        self.assertEqual(len(first), 14)
        self.assertEqual(first['dialogue'], '无')
        self.assertIn('当前分镜为故事开篇', first['video_motion_prompt'])
        self.assertIn(self.plan['rows'][0]['out'], second['video_motion_prompt'])
        self.assertNotIn('还走吗', second['image_generation_prompt'])
        self.assertEqual(second['video_motion_prompt'].count('时间段：'), 3)
        self.assertEqual([k for k, _ in COLUMNS], list(second))

    def test_keep_original_and_speak_translation_once(self):
        self.plan['lines'][0]['spoken'] = 'Still ticking?'
        row = render_rows(self.plan)[1]
        self.assertIn('还走吗？', row['dialogue'])
        self.assertNotIn('还走吗？', row['video_motion_prompt'])
        self.assertEqual(row['video_motion_prompt'].count('Still ticking?'), 1)

    def test_no_skipped_reordered_or_repeated_speech(self):
        beats = self.plan['rows'][1]['beats']
        for ids in [[], ['L1', 'L1'], ['L2', 'L1'], ['missing']]:
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                beats[0]['lines'] = ids
                render_rows(self.plan)

    def test_bad_time_windows(self):
        row = self.plan['rows'][0]
        for start, end, duration in [(1, 6, 6), (3, 6, 6), (2, 5, 6), (2, 16, 16),
                                     (2, 4, 4), (2, 2, 6), (2, 6, float('nan'))]:
            with self.subTest(start=start, end=end, duration=duration), self.assertRaises(ValueError):
                row['duration'] = duration
                row['beats'][1].update(start=start, end=end)
                render_rows(self.plan)

    def test_dangling_reference_and_missing_speaker(self):
        row = self.plan['rows'][1]
        row['refs']['P2'] = '表带'
        with self.assertRaises(ValueError):
            render_rows(self.plan)
        del row['refs']['P2']
        del row['cast']['C2']
        with self.assertRaises(ValueError):
            render_rows(self.plan)

    def test_table_escaping(self):
        self.plan['rows'][0]['plot'] = '左|右\n<画面>'
        result = markdown(render_rows(self.plan))
        self.assertEqual(len(result.splitlines()), 4)
        self.assertIn(r'左\|右<br>&lt;画面&gt;', result)

    def test_stdin_and_outgoing_state(self):
        self.plan['rows'][0]['out'] = '指腹仍压在表耳上。'
        raw = subprocess.check_output([sys.executable, str(ROOT / 'scripts/script_v2.py'), '-'],
                                      input=json.dumps(self.plan, ensure_ascii=False).encode('utf-8'))
        self.assertIn('前一个分镜描述：指腹仍压在表耳上。', raw.decode('utf-8'))

    def test_cli(self):
        raw = subprocess.check_output([sys.executable, str(ROOT / 'scripts/script_v2.py'),
                                       str(EXAMPLE), '--format', 'json'])
        self.assertEqual(json.loads(raw), render_rows(self.plan))


if __name__ == '__main__':
    unittest.main()
