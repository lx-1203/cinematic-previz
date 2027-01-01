"""Render a locally authored shot plan as a Script V2 review table, without network access."""
import argparse
import html
import json
from pathlib import Path
import sys

COLUMNS = (
    ('shot_number', '镜号'), ('duration_seconds', '时长'), ('plot_description', '画面描述'),
    ('shot_size', '景别'), ('character_action', '角色动作'), ('emotion', '情绪'),
    ('scene_tags', '场景标签'), ('lighting_and_atmosphere', '光影氛围'),
    ('audio_effects', '音效'), ('dialogue', '对白'), ('image_generation_prompt', '分镜提示词'),
    ('video_motion_prompt', '视频运动提示词'), ('characters', '人物'), ('video_reference', '参考'),
)
BEAT_FIELDS = (('avoid', '禁止'), ('keep', '约束'), ('blocking', '站位与朝向'),
               ('camera', '运镜'), ('sound', '音效'))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    require(isinstance(value, str) and value.strip(), '缺少非空文字')
    return value


def number(value):
    require(type(value) in (int, float) and 0 <= value <= 15, '时码须在 0–15 秒内')
    return value


def sequence(value):
    require(isinstance(value, list), '需要列表')
    return value


def render_rows(plan):
    assets = plan['assets']
    require(isinstance(assets, dict), 'assets 应为代号与设定的映射')

    def name(key):
        require(text(key) in assets, f'未登记资产 {key}')
        return text(assets[key])

    lines = {}
    for line in sequence(plan['lines']):
        key = text(line['id'])
        require(key not in lines, f'重复台词 {key}')
        name(line['speaker'])
        lines[key] = line

    used, result = [], []
    previous = '当前分镜为故事开篇'
    for index, row in enumerate(sequence(plan['rows']), 1):
        duration = number(row['duration'])
        require(duration >= 5, f'第{index}段不足 5 秒')
        cast, refs = row['cast'], row['refs']
        require(isinstance(cast, dict) and isinstance(refs, dict), 'cast 和 refs 应为映射')
        characters = '\n'.join(f'{name(k)}（{text(role)}）' for k, role in cast.items()) or '无人'
        scene = name(row['scene'])
        reference = '\n'.join([f'{row["scene"]} {scene}'] +
                              [f'{k} {name(k)} / {text(v)}'
                               for mapping in (cast, refs) for k, v in mapping.items()])
        cursor = 0
        blocks, dialogue = [], []
        for beat in sequence(row['beats']):
            start, end = number(beat['start']), number(beat['end'])
            require(start == cursor and end > start, f'第{index}段 {cursor} 秒处时码不连续')
            cursor = end
            picture = text(beat['picture'])
            for key in sequence(beat.get('lines', [])):
                require(text(key) in lines, f'未登记台词 {key}')
                line = lines[key]
                speaker = line['speaker']
                require(speaker in cast, f'第{index}段未列说话人 {speaker}')
                who = f'{name(speaker)}（{text(line["mode"])}）'
                dialogue.append(f'{who}：{text(line["text"])}')
                picture += f' {who}：“{text(line.get("spoken", line["text"]))}”'
                used.append(key)
            blocks.append('\n'.join([f'时间段：{start}-{end}秒', '画面：' + picture] +
                                    [label + '：' + text(beat[k]) for k, label in BEAT_FIELDS]))
        require(cursor == duration, f'第{index}段出点与时长不符')
        locks = sequence(row['locks'])
        require(locks, f'第{index}段缺输出约束')
        motion = '\n\n---\n\n'.join([
            '出场角色：\n' + characters, '背景场景：\n' + text(row['background']),
            '声音参考规则：\n' + text(row['voice']), '参考图使用规则：\n' + text(row['reference']),
            previous, '\n\n'.join(blocks),
            '输出约束：\n' + '\n'.join(f'{i}. {text(v)}' for i, v in enumerate(locks, 1))])
        plot = text(row['plot'])
        values = [index, duration, plot, text(row['size']), text(row['action']), text(row['emotion']),
                  scene, text(row['light']), text(row['sound']), '\n'.join(dialogue) or '无',
                  text(row['frame']) + '[视觉风格：' + text(plan['style']) + ']', motion,
                  characters, reference]
        result.append(dict(zip((k for k, _ in COLUMNS), values)))
        previous = '前一个分镜描述：' + text(row.get('out', plot))
    require(result, '缺少分镜')
    require(used == list(lines), f'台词漏排、重复或错序，原顺序 {list(lines)}，实际 {used}')
    return result


def markdown(rows):
    def escape(value):
        return html.escape(str(value), quote=False).replace('\\', '\\\\').replace('|', r'\|').replace('\n', '<br>')

    def table_row(cells):
        return '| ' + ' | '.join(escape(cell) for cell in cells) + ' |'

    return '\n'.join([table_row(label for _, label in COLUMNS), table_row(['---'] * len(COLUMNS))] +
                     [table_row(row[k] for k, _ in COLUMNS) for row in rows])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan', help='UTF-8 JSON path, or - for standard input')
    parser.add_argument('--format', choices=['json', 'markdown'], default='markdown')
    args = parser.parse_args()
    try:
        data = sys.stdin.buffer.read() if args.plan == '-' else Path(args.plan).read_bytes()
        rows = render_rows(json.loads(data.decode('utf-8-sig')))
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        parser.error(f'请核对稿件字段与取值：{exc}')
    sys.stdout.reconfigure(encoding='utf-8')
    print(json.dumps(rows, ensure_ascii=False, indent=2) if args.format == 'json' else markdown(rows))


if __name__ == '__main__':
    main()
