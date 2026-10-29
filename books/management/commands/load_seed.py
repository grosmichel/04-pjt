"""
기본 제공 도서(seed/books.json, seed/covers/)를 DB와 MEDIA_ROOT 에 등록

위치: <앱>/management/commands/load_seed.py
실행: python manage.py load_seed

- 표지: seed/covers/* -> MEDIA_ROOT/covers/ 로 복사 (이미 있으면 건너뜀)
- 도서: control_no 기준 update_or_create
  (loaddata 는 pk 기준이라 사용자가 등록한 도서를 덮어쓸 수 있으므로 사용하지 않음)
"""
import json
import shutil
from pathlib import Path

from django.apps import apps
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction


class Command(BaseCommand):
    help = '기본 제공 도서(seed/)를 DB와 MEDIA_ROOT 에 등록합니다.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--seed-dir', default=Path(settings.BASE_DIR) / 'seed',
            help='books.json 과 covers/ 가 있는 폴더 (기본: BASE_DIR/seed)',
        )

    def handle(self, *args, **options):
        seed_dir = Path(options['seed_dir'])
        fixture = seed_dir / 'books.json'
        if not fixture.exists():
            raise CommandError(f'{fixture} 가 없습니다. make_seed.py 를 먼저 실행하세요.')

        copied = self.copy_covers(seed_dir / 'covers')

        records = json.loads(fixture.read_text(encoding='utf-8'))
        created = updated = 0
        with transaction.atomic():
            for record in records:
                model = apps.get_model(record['model'])
                fields = dict(record['fields'])
                control_no = fields.pop('control_no')
                _, is_new = model.objects.update_or_create(
                    control_no=control_no, defaults=fields,
                )
                if is_new:
                    created += 1
                else:
                    updated += 1

        self.stdout.write(self.style.SUCCESS(
            f'표지 {copied}개 복사, 도서 {created}건 생성 / {updated}건 갱신'
        ))

    def copy_covers(self, src_dir):
        if not src_dir.exists():
            return 0
        dest_dir = Path(settings.MEDIA_ROOT) / 'covers'
        dest_dir.mkdir(parents=True, exist_ok=True)
        copied = 0
        for src in src_dir.iterdir():
            dest = dest_dir / src.name
            if not dest.exists():
                shutil.copy2(src, dest)
                copied += 1
        return copied
