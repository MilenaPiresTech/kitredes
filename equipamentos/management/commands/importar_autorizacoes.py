
import csv

from django.core.management.base import BaseCommand
from equipamentos.models import AutorizacaoAcesso


class Command(BaseCommand):
    help = 'Importa matrículas e e-mails autorizados de um CSV'

    def add_arguments(self, parser):
        parser.add_argument('arquivo', type=str)

    def handle(self, *args, **options):

        arquivo = options['arquivo']
        total = 0

        with open(arquivo, encoding='utf-8-sig') as planilha:
            leitor = csv.DictReader(planilha, delimiter=';')

            for linha in leitor:

                matricula = linha['matricula'].strip()
                email = linha['email'].strip().lower()
                tipo = linha['tipo_usuario'].strip().lower()

                situacao = linha.get(
                    'situacao', 'nao_cursou'
                ).strip().lower()

                if tipo not in ['aluno', 'professor']:
                    self.stdout.write(
                        self.style.WARNING(
                            f'Tipo inválido: {matricula}'
                        )
                    )
                    continue

                if tipo == 'aluno' and situacao not in [
                    'cursando', 'concluida'
                ]:
                    continue

                AutorizacaoAcesso.objects.update_or_create(
                    matricula=matricula,
                    defaults={
                        'email': email,
                        'tipo_usuario': tipo,
                        'situacao': situacao,
                        'autorizado': True,
                    }
                )

                total += 1

        self.stdout.write(
            self.style.SUCCESS(
                f'{total} autorizações importadas ou atualizadas.'
            )
        )
