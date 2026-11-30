"""Regression cases for literal filenames and platform-native reference receipts."""
import unittest

from validate_execution import Check, check_native_references
from validate_prompt_format import textual_asset_reference


class ReferenceTests(unittest.TestCase):
    def test_updream_native_round_trip(self):
        from updream_mentions import bind_legacy_prompt, MENTION
        assets = {'pose.png': 'https://example.org/current.png'}
        prompt = bind_legacy_prompt('手势取《pose.png》，海报标题《春天》。', assets)
        self.assertEqual(MENTION.findall(prompt), list(assets.items()))
        self.assertIn('《春天》', prompt)
        self.assertIsNone(textual_asset_reference(prompt))
        self.assertIsNotNone(textual_asset_reference(prompt + '参考 old.png'))
        self.assertEqual(bind_legacy_prompt(prompt, assets), prompt)
        with self.assertRaises(ValueError):
            bind_legacy_prompt('《pose.png》', {'pose.png':'name without an actual URL'})

    def test_textual_refs(self):
        for text in ['手部见《取伞.png》', '参考“取伞.webp”', '起幅取《新版首帧-单伞取物》', '参考 pose.jpg',
                     '（参考节点 12345678）', '人物按C06定妆12345678', '12345678用于礼堂全景',
                     '以12345678约束白发', '编号12345678的试音04']:
            with self.subTest(text=text):
                self.assertTrue(textual_asset_reference(text))

    def test_role_in_bound_filename_is_not_a_placeholder(self):
        from test_validate_prompt_format import VALID
        from validate_prompt_format import validate
        body = VALID.replace('中年', '参考@[协会角色.png](https://example.org/ref.png)')
        self.assertEqual(validate(body)['errors'], [])

    def test_unbound_at_filename_beside_a_valid_mention(self):
        row = dict(role='start', asset_id='abc', kind='mention', slot='image:1')
        checker = Check(None)
        check_native_references(checker, dict(expected_references=[row], platform='updream'),
                                dict(native_references=[dict(row, token='@图片1')], adapter='editor',
                                     text='起幅取@图片1，手势取@old.png'))
        self.assertIn('NATIVE_REFERENCE_MISSING', {e['code'] for e in checker.errors})

    def test_ordinary_title_and_native_display_name(self):
        for text in ['海报上写着《非凡之爱》。', '造型取 @pose.png 。', '手部动作清晰。',
                     '148号牌，1994年10月，00:07.100切入。', '3000000用于购买种子。',
                     '造型取 @[高龄定妆12345678](https://example.org/a12345678.png)。']:
            self.assertIsNone(textual_asset_reference(text))

    def test_binding_identity_and_order(self):
        a = dict(role='character', asset_id='123', kind='mention', slot='image:2')
        b = dict(role='pose', asset_id='456', kind='mention', slot='image:1')
        expected = dict(expected_references=[a, b], platform='updream')
        refs = [dict(a, token='@图片2'), dict(b, token='@图片1')]
        def check(rows):
            checker = Check(None)
            check_native_references(checker, expected, dict(native_references=rows, text='@图片2依照@图片1取伞', adapter='editor'))
            return {e['code'] for e in checker.errors}
        self.assertFalse(check(refs))
        self.assertIn('NATIVE_REFERENCE_MISMATCH', check(refs[::-1]))
        self.assertIn('NATIVE_REFERENCE_MISMATCH', check([dict(refs[0], asset_id='old'), refs[1]]))
        self.assertIn('NATIVE_REFERENCE_MISMATCH', check([]))
        self.assertIn('NATIVE_REFERENCE_OCCURRENCES', check(refs[::-1]))

    def test_plain_at_is_not_readback(self):
        check = Check(None)
        check_native_references(check, dict(expected_references=[]), dict(native_references=[], text='@图片1'))
        self.assertIn('NATIVE_REFERENCE_MISSING', {e['code'] for e in check.errors})

    def test_numeric_slot_prefix_is_not_a_match(self):
        ref = dict(role='pose', asset_id='x', kind='mention', slot='image:1')
        check = Check(None)
        check_native_references(check, dict(expected_references=[ref], platform='updream'),
                                dict(native_references=[dict(ref, token='@图片1')], adapter='editor', text='参照@图片10'))
        self.assertIn('NATIVE_REFERENCE_OCCURRENCES', {e['code'] for e in check.errors})

    def test_structured_port_and_asset_free_shot(self):
        for refs in ([], [dict(role='start', asset_id='abc', kind='port', slot='first_frame')]):
            check = Check(None)
            check_native_references(check, dict(expected_references=refs, platform='libtv'),
                                    dict(native_references=refs, adapter='remote_mcp', text='从起幅向前走。'))
            self.assertEqual(check.errors, [])
