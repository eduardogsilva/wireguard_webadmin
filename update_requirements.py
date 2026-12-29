"""
Regenerate the pinned requirements.txt of every image from its requirements.in and check that nothing breaks.

The new files only replace the current ones when every step passes. Logs are kept in .tmp/update_requirements/logs.

The upgrade step migrates a copy of the development database (or the one given with --upgrade-db), so pending
migrations are tested against existing data. The original database is never changed.

Usage: ./update_requirements.sh [--upgrade-db PATH] [--skip-upgrade-db] [--skip-audit] [--skip-build] [--yes]
"""
import argparse
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
WORK_DIR = BASE_DIR / '.tmp' / 'update_requirements'
LOG_DIR = WORK_DIR / 'logs'
PYTHON_VERSION = '3.14'
WHEEL_PLATFORMS = {
    'x86_64': ['manylinux_2_28_x86_64', 'manylinux_2_17_x86_64', 'manylinux2014_x86_64', 'manylinux1_x86_64'],
    'aarch64': ['manylinux_2_28_aarch64', 'manylinux_2_17_aarch64', 'manylinux2014_aarch64'],
}
BUILD_TAG = 'requirements-check'
IMAGE_TEST_SETTINGS = (
    "DEBUG = False\n"
    "ALLOWED_HOSTS = ['wireguard-webadmin']\n"
    "CSRF_TRUSTED_ORIGINS = ['http://wireguard-webadmin']\n"
    "SECRET_KEY = 'requirements-check'\n"
)
UPGRADE_DB_MAX_AGE_DAYS = 7
UPGRADE_DB_COPY = WORK_DIR / 'upgrade' / 'database.sqlite3'
GROWING_TABLES = {'django_migrations', 'django_content_type', 'auth_permission'}
STACK_PROJECT = 'wwa-requirements-check'
STACK_COMPOSE_FILE = BASE_DIR / 'testing-docker-compose-caddy.yml'
STACK_DIR = WORK_DIR / 'stack'
STACK_TIMEOUT_SECONDS = 240
STACK_IMAGES = {
    'wireguard-webadmin': 'eduardosilva/wireguard_webadmin',
    'wireguard-webadmin-cron': 'eduardosilva/wireguard_webadmin_cron',
    'wireguard-webadmin-rrdtool': 'eduardosilva/wireguard_webadmin_rrdtool',
    'wireguard-webadmin-dns': 'eduardosilva/wireguard_webadmin_dns',
    'wireguard-webadmin-caddy': 'eduardosilva/wireguard_webadmin_caddy',
    'wireguard-webadmin-auth-gateway': 'eduardosilva/wireguard_webadmin_auth_gateway',
}
STACK_ENVIRONMENT = {
    'SERVER_ADDRESS': 'localhost',
    'DEBUG_MODE': 'False',
    'TIMEZONE': 'UTC',
    'EXTRA_ALLOWED_HOSTS': '',
    'WIREGUARD_STATUS_CACHE_ENABLED': 'True',
    'WIREGUARD_STATUS_CACHE_WEB_LOAD_PREVIOUS_COUNT': '9',
    'WIREGUARD_STATUS_CACHE_REFRESH_INTERVAL': '60',
    'VPN_CLIENTS_CAN_ACCESS_DJANGO': 'False',
    'WIREGUARD_MTU': '',
    'DISABLE_AUTO_APPLY': '',
}
# (service, url, Host header): every page must answer with HTTP 200 once the stack is up
STACK_CHECKS = [
    ('wireguard-webadmin', 'http://127.0.0.1:8000/accounts/login/', 'wireguard-webadmin'),
    ('wireguard-webadmin', 'https://localhost/accounts/login/', 'localhost'),
]
STACK_CHECK_SCRIPT = (
    'import ssl, sys, urllib.request\n'
    'request = urllib.request.Request(sys.argv[1], headers={"Host": sys.argv[2]})\n'
    'response = urllib.request.urlopen(request, context=ssl._create_unverified_context(), timeout=10)\n'
    'print(response.status, response.geturl())\n'
)
COVERAGE_OMIT = '*/migrations/*,*/tests*.py,*/tests/*,manage.py,update_requirements.py,containers/*,*/.tmp/*'


@dataclass
class Project:
    name: str
    directory: Path
    image: str
    imports: list
    scripts: list = field(default_factory=list)

    @property
    def environment(self):
        return WORK_DIR / 'environments' / self.name

    @property
    def python(self):
        return self.environment / 'bin' / 'python'

    @property
    def new_requirements(self):
        return WORK_DIR / 'requirements' / self.name / 'requirements.txt'


PROJECTS = [
    Project('webadmin', BASE_DIR, 'eduardosilva/wireguard_webadmin',
            ['django', 'crispy_forms', 'crispy_bootstrap5', 'whitenoise', 'gunicorn', 'pyotp', 'qrcode', 'PIL',
             'argon2', 'pytz', 'requests', 'joserfc']),
    Project('auth-gateway', BASE_DIR / 'containers' / 'auth-gateway', 'eduardosilva/wireguard_webadmin_auth_gateway',
            ['fastapi', 'uvicorn', 'authlib', 'httpx', 'jinja2', 'multipart', 'pydantic_settings', 'pyotp', 'limits',
             'argon2']),
    Project('rrdtool', BASE_DIR / 'containers' / 'rrdtool', 'eduardosilva/wireguard_webadmin_rrdtool',
            ['requests'], ['wgrrd.py']),
    Project('cluster_node', BASE_DIR / 'containers' / 'cluster_node', 'eduardosilva/wireguard-webadmin-cluster-node',
            ['requests'], ['cluster_worker.py', 'speed_limits.py']),
]


class StepFailed(Exception):
    def __init__(self, message, step=None):
        super().__init__(message)
        self.step = step


class Report:
    def __init__(self):
        self.results = []

    def add(self, step, status, detail=''):
        self.results.append((step, status, detail))
        print(f'  {status:<8} {detail}' if detail else f'  {status}')

    @property
    def failed(self):
        return any(status == 'FAILED' for step, status, detail in self.results)

    def show(self):
        print('\nSummary')
        for step, status, detail in self.results:
            print(f'  {step:<28} {status:<8} {detail}')


def run(arguments, log_name, cwd=BASE_DIR, environment=None, check=True, separate_stderr=False):
    log_path = LOG_DIR / f'{log_name}.log'
    with open(log_path, 'a') as log_file:
        log_file.write(f'$ {" ".join(str(argument) for argument in arguments)}\n')
        log_file.flush()
        result = subprocess.run(
            [str(argument) for argument in arguments], cwd=cwd, env=environment, stdout=subprocess.PIPE,
            stderr=subprocess.PIPE if separate_stderr else subprocess.STDOUT, text=True,
        )
        log_file.write(result.stdout + '\n')
        if separate_stderr and result.stderr:
            log_file.write(result.stderr + '\n')
    if check and result.returncode != 0:
        tail = '\n'.join(result.stdout.strip().splitlines()[-15:])
        raise StepFailed(f'{" ".join(str(argument) for argument in arguments[:4])} failed, see {log_path}\n{tail}')
    return result


def read_requirements(path):
    requirements = {}
    if not path.exists():
        return requirements
    for line in path.read_text().splitlines():
        if '==' in line:
            name, version = line.strip().split('==', 1)
            requirements[name.lower().replace('_', '-')] = (name, version)
    return requirements


def resolve(project):
    if project.environment.exists():
        shutil.rmtree(project.environment)
    run([sys.executable, '-m', 'venv', project.environment], f'resolve-{project.name}')
    run([project.python, '-m', 'pip', 'install', '--quiet', '--upgrade', 'pip'], f'resolve-{project.name}')
    run([project.python, '-m', 'pip', 'install', '--quiet', '-r', project.directory / 'requirements.in'],
        f'resolve-{project.name}')
    run([project.python, '-m', 'pip', 'check'], f'resolve-{project.name}')
    frozen = run([project.python, '-m', 'pip', 'freeze', '--exclude', 'pip'], f'resolve-{project.name}').stdout
    project.new_requirements.parent.mkdir(parents=True, exist_ok=True)
    project.new_requirements.write_text(frozen)


def describe_changes(project):
    current = read_requirements(project.directory / 'requirements.txt')
    new = read_requirements(project.new_requirements)
    changes = []
    for key in sorted(set(current) | set(new)):
        if key not in new:
            changes.append(f'    - {current[key][0]} {current[key][1]} (removed)')
        elif key not in current:
            changes.append(f'    + {new[key][0]} {new[key][1]} (added)')
        elif current[key][1] != new[key][1]:
            major_change = current[key][1].split('.')[0] != new[key][1].split('.')[0]
            marker = '  <- major version' if major_change else ''
            changes.append(f'    {new[key][0]}: {current[key][1]} -> {new[key][1]}{marker}')
    return changes


def check_wheels(project):
    for architecture, platforms in WHEEL_PLATFORMS.items():
        download_dir = WORK_DIR / 'wheels' / project.name / architecture
        platform_arguments = [argument for platform in platforms for argument in ('--platform', platform)]
        run([sys.executable, '-m', 'pip', 'download', '--quiet', '--no-deps', '--only-binary', ':all:',
             *platform_arguments, '--python-version', PYTHON_VERSION, '--implementation', 'cp',
             '--dest', download_dir, '-r', project.new_requirements], f'wheels-{project.name}')


def check_imports(project):
    run([project.python, '-c', f'import {", ".join(project.imports)}'], f'imports-{project.name}')
    for script in project.scripts:
        module = Path(script).stem
        run([project.python, '-c', f'import {module}'], f'imports-{project.name}', cwd=project.directory)


def test_summary(result, log_name):
    tests_ran = re.search(r'^Ran (\d+) tests?', result.stdout, re.MULTILINE)
    skipped = re.search(r'skipped=(\d+)', result.stdout)
    summary = f'{tests_ran.group(1) if tests_ran else "?"} tests'
    if skipped:
        summary += f', {skipped.group(1)} skipped'
    if result.returncode != 0:
        tail = '\n'.join(result.stdout.strip().splitlines()[-15:])
        raise StepFailed(f'{summary}, see {LOG_DIR / f"{log_name}.log"}\n{tail}')
    return summary


def run_django_tests(project, report):
    environment = {**os.environ, 'PYTHONWARNINGS': 'always::DeprecationWarning'}
    run([project.python, 'manage.py', 'check'], 'django', environment=environment)
    run([project.python, 'manage.py', 'makemigrations', '--check', '--dry-run'], 'django', environment=environment)
    run([project.python, '-m', 'pip', 'install', '--quiet', 'coverage'], 'django')
    coverage_environment = {**environment, 'COVERAGE_FILE': str(WORK_DIR / 'coverage.data')}
    result = run([project.python, '-m', 'coverage', 'run', '--source', '.', '--omit', COVERAGE_OMIT,
                  'manage.py', 'test', '--noinput'], 'django', environment=coverage_environment, check=False)
    report.add('django tests', 'ok', test_summary(result, 'django'))

    warning_pattern = r'^\S+:\d+: (\w*(?:DeprecationWarning|RemovedInDjango\d+Warning)): (.+)$'
    warnings = {}
    for category, message in re.findall(warning_pattern, result.stdout, re.MULTILINE):
        warnings[(category, message)] = warnings.get((category, message), 0) + 1
    for (category, message), count in sorted(warnings.items()):
        print(f'    {category} (x{count}): {message}')
    report.add('deprecation warnings', 'warning' if warnings else 'ok', f'{len(warnings)} distinct')


def report_coverage(project, report):
    environment = {**os.environ, 'COVERAGE_FILE': str(WORK_DIR / 'coverage.data')}
    result = run([project.python, '-m', 'coverage', 'report', '--sort', 'cover'], 'coverage', environment=environment)
    total = result.stdout.strip().splitlines()[-1].split()[-1]
    run([project.python, '-m', 'coverage', 'html', '--directory', WORK_DIR / 'coverage'], 'coverage',
        environment=environment)
    applications = {}
    for line in result.stdout.splitlines():
        columns = line.split()
        if len(columns) >= 4 and columns[0].endswith('.py') and '/' in columns[0]:
            statements, missing = int(columns[1]), int(columns[2])
            application = columns[0].split('/')[0]
            total_statements, total_missing = applications.get(application, (0, 0))
            applications[application] = (total_statements + statements, total_missing + missing)
    for application, (statements, missing) in sorted(
            applications.items(), key=lambda item: (item[1][0] - item[1][1]) / item[1][0]):
        print(f'    {application:<22} {100 * (statements - missing) / statements:5.1f}% of {statements} lines')
    report.add('coverage', 'ok', f'{total} of the Django code, report in {WORK_DIR / "coverage" / "index.html"}')


def run_auth_gateway_tests(project, report):
    run([project.python, '-m', 'pip', 'install', '--quiet', 'pytest'], 'auth-gateway')
    result = run([project.python, '-m', 'pytest', '-q', 'tests'], 'auth-gateway', cwd=project.directory)
    report.add('auth-gateway tests', 'ok', result.stdout.strip().splitlines()[-1].strip('= '))


def run_audit():
    tool_environment = WORK_DIR / 'environments' / 'pip-audit'
    tool_python = tool_environment / 'bin' / 'python'
    if not tool_python.exists():
        run([sys.executable, '-m', 'venv', tool_environment], 'audit')
        run([tool_python, '-m', 'pip', 'install', '--quiet', 'pip-audit'], 'audit')
    findings = []
    for project in PROJECTS:
        result = run([tool_python, '-m', 'pip_audit', '--disable-pip', '--no-deps', '--progress-spinner', 'off',
                      '-r', project.new_requirements], 'audit', check=False, separate_stderr=True)
        if result.returncode != 0:
            findings.append(f'{project.name}:\n{result.stdout.strip() or "the audit could not be completed"}')
    if findings:
        raise StepFailed('\n'.join(findings))


def default_database_path():
    result = subprocess.run(
        [sys.executable, '-c', 'from django.conf import settings; print(settings.DATABASES["default"]["NAME"])'],
        cwd=BASE_DIR, env={**os.environ, 'DJANGO_SETTINGS_MODULE': 'wireguard_webadmin.settings'},
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
    )
    return Path(result.stdout.strip().splitlines()[-1]) if result.returncode == 0 and result.stdout.strip() else None


def confirm_upgrade_database(database_path, assume_yes):
    modified = datetime.fromtimestamp(database_path.stat().st_mtime)
    age_days = (datetime.now() - modified).days
    print(f'Upgrade database: {database_path}')
    print(f'  last modified {modified:%Y-%m-%d %H:%M} ({age_days} day(s) ago)')
    if age_days <= UPGRADE_DB_MAX_AGE_DAYS or assume_yes:
        return True
    print(f'  this database is older than {UPGRADE_DB_MAX_AGE_DAYS} days and may not reflect the current data.')
    if not sys.stdin.isatty():
        print('  not running in a terminal, use --yes to continue or --skip-upgrade-db to skip this step.')
        return False
    answer = input('  continue with this database? [y/N] ').strip().lower()
    return answer in ('y', 'yes')


def count_rows(database_path):
    with sqlite3.connect(f'file:{database_path}?mode=ro', uri=True) as connection:
        tables = [row[0] for row in connection.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%'")]
        return {table: connection.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0] for table in tables}


def run_upgrade_test(project, database_path, report):
    UPGRADE_DB_COPY.parent.mkdir(parents=True, exist_ok=True)
    for suffix in ('', '-wal', '-shm'):
        source = Path(f'{database_path}{suffix}')
        target = Path(f'{UPGRADE_DB_COPY}{suffix}')
        if source.exists():
            shutil.copyfile(source, target)
        elif target.exists():
            target.unlink()
    settings_module = UPGRADE_DB_COPY.parent / 'upgrade_settings.py'
    settings_module.write_text(
        'from wireguard_webadmin.settings import *\n\n'
        f"DATABASES = {{**DATABASES, 'default': {{**DATABASES['default'], 'NAME': {str(UPGRADE_DB_COPY)!r}}}}}\n"
    )
    environment = {
        **os.environ,
        'DJANGO_SETTINGS_MODULE': 'upgrade_settings',
        'PYTHONPATH': os.pathsep.join([str(settings_module.parent), str(BASE_DIR)]),
    }
    try:
        rows_before = count_rows(UPGRADE_DB_COPY)
        plan = run([project.python, 'manage.py', 'showmigrations', '--plan'], 'upgrade', environment=environment)
        pending = plan.stdout.count('[ ]')
        run([project.python, 'manage.py', 'migrate', '--noinput'], 'upgrade', environment=environment)
        run([project.python, 'manage.py', 'migrate', '--check'], 'upgrade', environment=environment)
        rows_after = count_rows(UPGRADE_DB_COPY)
    finally:
        for suffix in ('', '-wal', '-shm'):
            Path(f'{UPGRADE_DB_COPY}{suffix}').unlink(missing_ok=True)

    lost_rows = []
    for table, count in sorted(rows_before.items()):
        if table in GROWING_TABLES:
            continue
        if table not in rows_after:
            lost_rows.append(f'{table}: table removed ({count} rows)')
        elif rows_after[table] < count:
            lost_rows.append(f'{table}: {count} -> {rows_after[table]} rows')
    for line in lost_rows:
        print(f'    {line}')
    total_rows = sum(count for table, count in rows_before.items() if table not in GROWING_TABLES)
    detail = f'{pending} migration(s) applied on {total_rows} rows'
    report.add('upgrade database', 'warning' if lost_rows else 'ok',
               f'{detail}, {len(lost_rows)} table(s) lost rows' if lost_rows else detail)


def compose(arguments, log_name='stack', check=True, separate_stderr=False):
    return run(['docker', 'compose', '-p', STACK_PROJECT, '--env-file', STACK_DIR / 'stack.env',
                '-f', STACK_COMPOSE_FILE, '-f', STACK_DIR / 'override.yml', *arguments], log_name, check=check,
               separate_stderr=separate_stderr)


def write_stack_files():
    STACK_DIR.mkdir(parents=True, exist_ok=True)
    (STACK_DIR / 'stack.env').write_text(''.join(f'{key}={value}\n' for key, value in STACK_ENVIRONMENT.items()))
    lines = ['services:']
    for service, image in STACK_IMAGES.items():
        lines += [
            f'  {service}:',
            '    container_name: !reset null',
            f'    image: {image}:{BUILD_TAG}',
            "    restart: 'no'",
        ]
        if service == 'wireguard-webadmin':
            lines.append('    ports: !reset []')
    (STACK_DIR / 'override.yml').write_text('\n'.join(lines) + '\n')


def stack_services():
    output = compose(['ps', '--all', '--format', 'json'], separate_stderr=True).stdout.strip()
    containers = json.loads(output) if output.startswith('[') else [
        json.loads(line) for line in output.splitlines() if line.startswith('{')]
    return {container['Service']: container['State'] for container in containers}


def run_stack_test(report):
    write_stack_files()
    compose(['down', '-v', '--remove-orphans'], check=False)
    try:
        compose(['up', '-d'])
        deadline = time.monotonic() + STACK_TIMEOUT_SECONDS
        pending_checks = list(STACK_CHECKS)
        while pending_checks and time.monotonic() < deadline:
            service, url, host = pending_checks[0]
            result = compose(['exec', '-T', service, 'python', '-c', STACK_CHECK_SCRIPT, url, host], check=False,
                             separate_stderr=True)
            if result.returncode == 0 and result.stdout.startswith('200'):
                pending_checks.pop(0)
                continue
            stopped = [name for name, state in stack_services().items() if state != 'running']
            if stopped:
                raise StepFailed(f'container(s) stopped while starting: {", ".join(stopped)}, see {LOG_DIR / "stack-containers.log"}')
            time.sleep(5)
        if pending_checks:
            raise StepFailed(f'no answer from {pending_checks[0][1]} after {STACK_TIMEOUT_SECONDS}s, '
                             f'see {LOG_DIR / "stack-containers.log"}')
        time.sleep(10)
        stopped = [name for name, state in stack_services().items() if state != 'running']
        if stopped:
            raise StepFailed(f'container(s) stopped after starting: {", ".join(stopped)}, see {LOG_DIR / "stack-containers.log"}')
        services = stack_services()
    except StepFailed as error:
        raise StepFailed(str(error), 'stack startup')
    finally:
        compose(['logs', '--no-color', '--timestamps'], 'stack-containers', check=False)
        compose(['down', '-v', '--remove-orphans'], check=False)

    logs = (LOG_DIR / 'stack-containers.log').read_text()
    tracebacks = logs.count('Traceback (most recent call last)')
    detail = f'{len(services)} containers running, panel answers through Caddy'
    if tracebacks:
        report.add('stack startup', 'warning', f'{detail}, {tracebacks} traceback(s) in {LOG_DIR / "stack-containers.log"}')
    else:
        report.add('stack startup', 'ok', detail)


def install_new_requirements():
    for project in PROJECTS:
        current = project.directory / 'requirements.txt'
        backup = WORK_DIR / 'requirements' / project.name / 'requirements.txt.previous'
        shutil.copyfile(current, backup)
        shutil.copyfile(project.new_requirements, current)


def restore_previous_requirements():
    for project in PROJECTS:
        backup = WORK_DIR / 'requirements' / project.name / 'requirements.txt.previous'
        if backup.exists():
            shutil.copyfile(backup, project.directory / 'requirements.txt')


def build_images(report):
    environment = {**os.environ, 'TAG': BUILD_TAG}
    run(['docker', 'compose', '-f', 'docker-compose-build.yml', 'build'], 'build', environment=environment)
    report.add('docker build', 'ok', f'all images tagged {BUILD_TAG}')
    for project in PROJECTS:
        image = f'{project.image}:{BUILD_TAG}'
        run(['docker', 'run', '--rm', '--entrypoint', 'python', image, '-m', 'pip', 'check'], 'build')
        run(['docker', 'run', '--rm', '--entrypoint', 'python', image, '-c', f'import {", ".join(project.imports)}'],
            'build')
    report.add('image smoke tests', 'ok', 'pip check and imports in each image')

    image = f'{PROJECTS[0].image}:{BUILD_TAG}'
    test_command = (
        f'printf "%s" "{IMAGE_TEST_SETTINGS}" > wireguard_webadmin/production_settings.py '
        '&& python manage.py test --noinput'
    )
    # Some tests load the scripts of the other images, which are left out of the webadmin image
    containers_mount = f'{BASE_DIR / "containers"}:/app/containers:ro'
    result = run(['docker', 'run', '--rm', '-v', containers_mount, '--entrypoint', 'sh', image, '-c', test_command],
                 'image-tests', check=False)
    try:
        report.add('image django tests', 'ok', test_summary(result, 'image-tests'))
    except StepFailed as error:
        raise StepFailed(str(error), 'image django tests')

    run_stack_test(report)


def main():
    parser = argparse.ArgumentParser(description='Regenerate and check the pinned requirements of every image.')
    parser.add_argument('--skip-audit', action='store_true', help='do not check for known vulnerabilities')
    parser.add_argument('--skip-build', action='store_true', help='do not build the Docker images')
    parser.add_argument('--upgrade-db', type=Path, help='database used by the upgrade step (default: development database)')
    parser.add_argument('--skip-upgrade-db', action='store_true', help='do not test the migrations on a database copy')
    parser.add_argument('--yes', action='store_true', help='do not ask before using an old upgrade database')
    options = parser.parse_args()

    upgrade_database = None
    if not options.skip_upgrade_db:
        upgrade_database = options.upgrade_db or default_database_path()
        if upgrade_database is None or not upgrade_database.exists():
            print(f'Upgrade database not found ({upgrade_database}), the upgrade step will be skipped.')
            upgrade_database = None
        elif not confirm_upgrade_database(upgrade_database, options.yes):
            print('Stopped. Update the database or run with --skip-upgrade-db.')
            sys.exit(1)

    if LOG_DIR.exists():
        shutil.rmtree(LOG_DIR)
    LOG_DIR.mkdir(parents=True)
    report = Report()
    started = time.monotonic()

    steps = [
        ('resolve', lambda: [resolve(project) for project in PROJECTS]),
        ('wheels', lambda: [check_wheels(project) for project in PROJECTS]),
        ('imports', lambda: [check_imports(project) for project in PROJECTS]),
    ]
    for step, action in steps:
        print(f'\n[{step}]')
        try:
            action()
        except StepFailed as error:
            report.add(step, 'FAILED', str(error))
            break
        report.add(step, 'ok')

    if not report.failed:
        print('\n[changes]')
        for project in PROJECTS:
            changes = describe_changes(project)
            print(f'  {project.name}: {len(changes)} change(s)')
            for change in changes:
                print(change)

        print('\n[django]')
        try:
            run_django_tests(PROJECTS[0], report)
        except StepFailed as error:
            report.add('django tests', 'FAILED', str(error))

        print('\n[coverage]')
        try:
            report_coverage(PROJECTS[0], report)
        except StepFailed as error:
            report.add('coverage', 'warning', str(error))

        print('\n[upgrade database]')
        if upgrade_database is None:
            report.add('upgrade database', 'skipped')
        else:
            try:
                run_upgrade_test(PROJECTS[0], upgrade_database, report)
            except StepFailed as error:
                report.add('upgrade database', 'FAILED', str(error))

        print('\n[auth-gateway]')
        try:
            run_auth_gateway_tests(PROJECTS[1], report)
        except StepFailed as error:
            report.add('auth-gateway tests', 'FAILED', str(error))

        print('\n[pip-audit]')
        if options.skip_audit:
            report.add('pip-audit', 'skipped')
        else:
            try:
                run_audit()
                report.add('pip-audit', 'ok', 'no known vulnerabilities')
            except StepFailed as error:
                # A vulnerability may not have a fixed version yet, which should not hold the other updates
                report.add('pip-audit', 'warning', str(error))

    if not report.failed:
        install_new_requirements()
        print('\n[build]')
        if options.skip_build:
            report.add('docker build', 'skipped')
        else:
            try:
                build_images(report)
            except StepFailed as error:
                restore_previous_requirements()
                report.add(error.step or 'docker build', 'FAILED', str(error))
            except BaseException:
                restore_previous_requirements()
                raise

    report.show()
    minutes, seconds = divmod(int(time.monotonic() - started), 60)
    if report.failed:
        print(f'\nrequirements.txt files were not changed ({minutes}m{seconds:02d}s)')
        sys.exit(1)
    print(f'\nrequirements.txt files updated ({minutes}m{seconds:02d}s)')


if __name__ == '__main__':
    main()
