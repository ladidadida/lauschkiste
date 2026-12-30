"""The Samba share of the library."""

import typer

import lauschkiste.common.paths
from lauschkiste_cli import plugin
from lauschkiste_cli.setup import samba
from lauschkiste_cli.setup.base import Question, Step
from lauschkiste_cli.setup.system import StepSkipped


def _validate_samba_password(value):
    return None if len(value) >= samba.MIN_PASSWORD else f'The password needs at least {samba.MIN_PASSWORD} characters.'


class SambaStep(Step):
    name = 'samba'
    title = 'Samba share of the library'
    needs = ('system_setup',)
    questions = (
        Question('samba', 'Share the library (music and audiobooks) on the network via Samba (Windows/macOS file sharing)?',
                 default=False,
                 help='Not needed for uploading music: the web app can do that too.'),
    )

    def questions_for(self, ctx):
        if samba.has_user(ctx.system):
            return self.questions
        return (*self.questions, Question('samba_password', f'Samba password for {ctx.system.user} (at least '
                                          f'{samba.MIN_PASSWORD} characters)', kind='secret', default='',
                                          when=lambda answers: answers.get('samba'), validate=_validate_samba_password))

    def wanted(self, ctx):
        return bool(ctx.answer('samba'))

    def packages(self, ctx):
        return ['samba', 'samba-common-bin']

    def prepare(self, ctx):
        ctx.system.run('debconf-set-selections', root=True, input='samba-common samba-common/dhcp boolean false\n',
                       quiet=True, check=False)

    def _library_folder(self, ctx) -> str:
        return str(lauschkiste.common.paths.library_dir(ctx.load_config().getn('library', 'path', default=None)))

    def check(self, ctx):
        problems = []
        if samba.current_block(ctx.system) is None:
            problems.append('no Lauschkiste share in smb.conf')
        elif not samba.is_current(ctx.system, self._library_folder(ctx)):
            problems.append('the Lauschkiste share in smb.conf is outdated')
        if not samba.has_user(ctx.system):
            problems.append(f'no Samba user {ctx.system.user}')
        return problems

    def _ask_password(self, ctx) -> str:
        while True:
            password = typer.prompt(f'Samba password for {ctx.system.user} (at least {samba.MIN_PASSWORD} characters)',
                                    hide_input=True, confirmation_prompt=True)
            if len(password) >= samba.MIN_PASSWORD:
                return password
            typer.echo(f'The password needs at least {samba.MIN_PASSWORD} characters.')

    def apply(self, ctx):
        if not samba.has_user(ctx.system):
            password = ctx.answer('samba_password')
            if not password and ctx.assume_yes:
                raise StepSkipped("choosing the Samba password is interactive; run 'lauschctl setup samba' later "
                                  "or set it in the web app")
            samba.set_password(ctx.system, password or self._ask_password(ctx))
        samba.share(ctx.system, self._library_folder(ctx))
        plugin.add_to_config(ctx.config_path, ['samba'])
