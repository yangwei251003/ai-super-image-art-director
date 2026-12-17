import json
import tempfile
import unittest
from pathlib import Path
from examples.directions import build_board, NOTES, HERE

class DirectionTests(unittest.TestCase):
    def test_metadata_is_bound_by_id_and_brief(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            brief = json.loads((HERE/'offline_brief.json').read_text(encoding='utf8'))
            styles = [dict(id=k, score=1, family='test', name_zh=k, reason='x') for k in NOTES]
            prompts = [dict(style_id=k, exact_text=brief['exact_text'], lighting_prompt='<light>',
                            material_prompt='sample', negative_prompt=[], composition_prompt=NOTES[k][0])
                       for k in reversed(NOTES)]
            def build():
                for name, data in [('brief', brief), ('prompt-packages', prompts)]:
                    (folder/(name+'.json')).write_text(json.dumps(data), encoding='utf8')
                return build_board(folder, styles, folder)
            html = build()
            self.assertEqual(html.count('<mark>'),3)
            self.assertIn('&lt;light&gt;',html)
            brief['width'] += 1
            with self.assertRaises(ValueError):
                build()
            brief['width'] -= 1
            prompts[0]['style_id'] = 'unrelated'
            with self.assertRaises(ValueError):
                build()
