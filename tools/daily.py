import json
import secrets
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


def git(*args):
    subprocess.run(['git', *args], check=True)


def record_day(root, day):
    relative = Path('activity') / f'{day}.json'
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    state = json.loads(path.read_text(encoding='utf-8')) if path.exists() else {}
    completed = state.get('completed', 1 if state else 0)
    target = state.get('target')
    if target is None:
        target = secrets.randbelow(16) + 5
    if not 5 <= target <= 20 or not 0 <= completed <= target:
        raise ValueError('Invalid daily progress')
    git('config', 'user.name', 'Fairizzz')
    git('config', 'user.email', '240365327+Fairizzz@users.noreply.github.com')
    for number in range(completed + 1, target + 1):
        state.update({
            'date': day,
            'recorded_at': datetime.now(timezone.utc).isoformat(),
            'source': 'github-actions',
            'automated': True,
            'target': target,
            'completed': number,
        })
        path.write_text(json.dumps(state, indent=2) + '\n', encoding='utf-8')
        git('add', '--', relative.as_posix())
        git('commit', '-m', f'chore: automated daily heartbeat {day} ({number}/{target})')
        git('push', 'origin', 'HEAD:main')
    print(f'{day}: {target}/{target} automated entries completed')


if __name__ == '__main__':
    record_day(Path.cwd(), datetime.now(ZoneInfo('Europe/Warsaw')).date().isoformat())
