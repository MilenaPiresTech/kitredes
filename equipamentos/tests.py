import re
from unittest import mock

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .forms import EtapaForm
from .models import Atividade, AutorizacaoAcesso, Categoria, Equipamento, Etapa, ItemKit, Kit, Perfil
from .views import MAX_TENTATIVAS_CODIGO


class PermissoesCRUDTest(TestCase):

    def setUp(self):
        self.categoria = Categoria.objects.create(nome='Cabos e Conectores')

        professor = User.objects.create_user('PROF1', password='senhaforte123')
        Perfil.objects.create(
            usuario=professor, matricula='PROF1', tipo_usuario='professor'
        )

        aluno = User.objects.create_user('GBI12345', password='senhaforte123')
        Perfil.objects.create(
            usuario=aluno, matricula='GBI12345', tipo_usuario='aluno', semestre=3
        )

    def test_visitante_nao_acessa_lista_e_e_redirecionado_ao_login(self):
        resposta = self.client.get(reverse('lista_categorias'))
        self.assertRedirects(
            resposta,
            f"{reverse('login')}?next={reverse('lista_categorias')}"
        )

    def test_visitante_nao_consegue_excluir_categoria(self):
        self.client.post(reverse('excluir_categoria', args=[self.categoria.id]))
        self.assertTrue(Categoria.objects.filter(id=self.categoria.id).exists())

    def test_aluno_visualiza_lista(self):
        self.client.login(username='GBI12345', password='senhaforte123')
        resposta = self.client.get(reverse('lista_categorias'))
        self.assertEqual(resposta.status_code, 200)

    def test_aluno_nao_consegue_cadastrar_nem_excluir(self):
        self.client.login(username='GBI12345', password='senhaforte123')
        resposta = self.client.get(reverse('nova_categoria'))
        self.assertEqual(resposta.status_code, 302)

        self.client.post(reverse('excluir_categoria', args=[self.categoria.id]))
        self.assertTrue(Categoria.objects.filter(id=self.categoria.id).exists())

    def test_professor_pode_excluir(self):
        self.client.login(username='PROF1', password='senhaforte123')
        self.client.post(reverse('excluir_categoria', args=[self.categoria.id]))
        self.assertFalse(Categoria.objects.filter(id=self.categoria.id).exists())


class CadastroAlunoTest(TestCase):

    def setUp(self):
        AutorizacaoAcesso.objects.create(
            matricula='GBI12345',
            email='aluno1@ifbaiano.edu.br',
            tipo_usuario=AutorizacaoAcesso.ALUNO,
            situacao=AutorizacaoAcesso.CURSANDO,
        )
        self.dados = {
            'matricula': 'GBI12345',
            'nome': 'Aluno Um',
            'email': 'aluno1@ifbaiano.edu.br',
            'semestre': '3',
            'senha': 'senhaforte123',
            'confirmar_senha': 'senhaforte123',
        }

    def _solicitar_codigo(self):
        enviado = {}

        def captura(subject, message, from_email, recipient_list, **kwargs):
            enviado['mensagem'] = message
            return 1

        with mock.patch('equipamentos.views.send_mail', side_effect=captura):
            self.client.post(reverse('cadastro_aluno'), self.dados)

        return re.search(r'\d{6}', enviado['mensagem']).group(0)

    def test_codigo_errado_nao_cria_conta(self):
        self._solicitar_codigo()
        self.client.post(
            reverse('cadastro_aluno'),
            {**self.dados, 'codigo_enviado': '1', 'codigo_verificacao': '000000'}
        )
        self.assertFalse(User.objects.filter(username='GBI12345').exists())

    def test_codigo_certo_cria_conta_e_loga(self):
        codigo = self._solicitar_codigo()
        resposta = self.client.post(
            reverse('cadastro_aluno'),
            {**self.dados, 'codigo_enviado': '1', 'codigo_verificacao': codigo}
        )
        self.assertRedirects(resposta, reverse('inicio'))
        self.assertTrue(User.objects.filter(username='GBI12345').exists())
        self.assertIn('_auth_user_id', self.client.session)


class LogoutTest(TestCase):

    def setUp(self):
        user = User.objects.create_user('GBI12345', password='senhaforte123')
        Perfil.objects.create(
            usuario=user, matricula='GBI12345', tipo_usuario='aluno', semestre=3
        )

    def test_logout_por_post_encerra_sessao(self):
        self.client.login(username='GBI12345', password='senhaforte123')
        resposta = self.client.post(reverse('logout'))
        self.assertRedirects(resposta, reverse('login'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_logout_por_get_nao_encerra_sessao(self):
        self.client.login(username='GBI12345', password='senhaforte123')
        self.client.get(reverse('logout'))
        self.assertIn('_auth_user_id', self.client.session)


class LimiteTentativasCodigoTest(TestCase):

    def setUp(self):
        AutorizacaoAcesso.objects.create(
            matricula='GBI12345',
            email='aluno1@ifbaiano.edu.br',
            tipo_usuario=AutorizacaoAcesso.ALUNO,
            situacao=AutorizacaoAcesso.CURSANDO,
        )
        self.dados = {
            'matricula': 'GBI12345',
            'nome': 'Aluno Um',
            'email': 'aluno1@ifbaiano.edu.br',
            'semestre': '3',
            'senha': 'senhaforte123',
            'confirmar_senha': 'senhaforte123',
        }

    def _solicitar_codigo(self):
        enviado = {}

        def captura(subject, message, from_email, recipient_list, **kwargs):
            enviado['mensagem'] = message
            return 1

        with mock.patch('equipamentos.views.send_mail', side_effect=captura):
            self.client.post(reverse('cadastro_aluno'), self.dados)

        return re.search(r'\d{6}', enviado['mensagem']).group(0)

    def _confirmar(self, codigo):
        return self.client.post(
            reverse('cadastro_aluno'),
            {**self.dados, 'codigo_enviado': '1', 'codigo_verificacao': codigo}
        )

    def test_codigo_bloqueia_apos_5_erros_mesmo_se_correto(self):
        codigo = self._solicitar_codigo()
        for _ in range(MAX_TENTATIVAS_CODIGO):
            self._confirmar('000000')

        resposta = self._confirmar(codigo)

        self.assertFalse(User.objects.filter(username='GBI12345').exists())
        self.assertContains(resposta, 'Solicite um novo código')

    def test_quatro_erros_ainda_permitem_codigo_certo(self):
        codigo = self._solicitar_codigo()
        for _ in range(MAX_TENTATIVAS_CODIGO - 1):
            self._confirmar('000000')

        self._confirmar(codigo)

        self.assertTrue(User.objects.filter(username='GBI12345').exists())

    def test_novo_codigo_zera_o_bloqueio(self):
        self._solicitar_codigo()
        for _ in range(MAX_TENTATIVAS_CODIGO):
            self._confirmar('000000')

        novo_codigo = self._solicitar_codigo()
        self._confirmar(novo_codigo)

        self.assertTrue(User.objects.filter(username='GBI12345').exists())


class PermissoesConteudoTest(TestCase):

    def setUp(self):
        self.categoria = Categoria.objects.create(nome='Cabos e Conectores')
        self.kit = Kit.objects.create(nome='Kit Ethernet')

        professor = User.objects.create_user('PROF1', password='senhaforte123')
        Perfil.objects.create(
            usuario=professor, matricula='PROF1', tipo_usuario='professor'
        )

    def test_professor_cadastra_categoria(self):
        self.client.login(username='PROF1', password='senhaforte123')
        self.client.post(reverse('nova_categoria'), {'nome': 'Ferramentas', 'descricao': ''})
        self.assertTrue(Categoria.objects.filter(nome='Ferramentas').exists())

    def test_professor_exclui_kit(self):
        self.client.login(username='PROF1', password='senhaforte123')
        self.client.post(reverse('excluir_kit', args=[self.kit.id]))
        self.assertFalse(Kit.objects.filter(id=self.kit.id).exists())

    def test_aluno_nao_exclui_kit(self):
        aluno = User.objects.create_user('GBI12345', password='senhaforte123')
        Perfil.objects.create(
            usuario=aluno, matricula='GBI12345', tipo_usuario='aluno', semestre=3
        )
        self.client.login(username='GBI12345', password='senhaforte123')
        self.client.post(reverse('excluir_kit', args=[self.kit.id]))
        self.assertTrue(Kit.objects.filter(id=self.kit.id).exists())


class BuscaFiltroPaginacaoTest(TestCase):

    def setUp(self):
        self.cabos = Categoria.objects.create(nome='Cabos')
        self.ferramentas = Categoria.objects.create(nome='Ferramentas')
        Equipamento.objects.create(nome='Cabo CAT6 azul', categoria=self.cabos, quantidade=1)
        Equipamento.objects.create(nome='Alicate de crimpagem', categoria=self.ferramentas, quantidade=1)
        User.objects.create_user('GBI12345', password='senhaforte123')

    def setUpLogin(self):
        self.client.login(username='GBI12345', password='senhaforte123')

    def test_busca_por_nome(self):
        self.setUpLogin()
        resposta = self.client.get(reverse('lista_equipamentos'), {'q': 'CAT6'})
        self.assertContains(resposta, 'Cabo CAT6 azul')
        self.assertNotContains(resposta, 'Alicate de crimpagem')

    def test_filtro_por_categoria(self):
        self.setUpLogin()
        resposta = self.client.get(
            reverse('lista_equipamentos'), {'categoria': self.ferramentas.id}
        )
        self.assertContains(resposta, 'Alicate de crimpagem')
        self.assertNotContains(resposta, 'Cabo CAT6 azul')

    def test_paginacao_mantem_busca(self):
        self.setUpLogin()
        for i in range(10):
            Equipamento.objects.create(nome=f'Cabo extra {i}', categoria=self.cabos, quantidade=1)
        resposta = self.client.get(reverse('lista_equipamentos'), {'q': 'Cabo'})
        self.assertContains(resposta, 'page=2&q=Cabo')


class OrdemEtapaUnicaTest(TestCase):

    def setUp(self):
        categoria = Categoria.objects.create(nome='Cabos')
        self.kit = Kit.objects.create(nome='Kit Ethernet')
        self.atividade = Atividade.objects.create(
            titulo='Montagem de cabos', objetivo='x', kit=self.kit
        )
        Etapa.objects.create(
            titulo='Separar materiais', descricao='d', ordem=1,
            atividade=self.atividade
        )

    def test_banco_recusa_duas_etapas_com_mesma_ordem(self):
        from django.db import IntegrityError, transaction
        with self.assertRaises(IntegrityError), transaction.atomic():
            Etapa.objects.create(
                titulo='Outra', descricao='d', ordem=1,
                atividade=self.atividade
            )

    def test_formulario_mostra_erro_para_ordem_repetida(self):
        form = EtapaForm(data={
            'titulo': 'Crimpar', 'descricao': 'd', 'ordem': 1,
            'atividade': self.atividade.id,
        })
        self.assertFalse(form.is_valid())
        self.assertTrue(form.errors, 'o formulário deveria recusar a ordem repetida')
        self.assertIn('Etapa with this Atividade and Ordem already exists.', str(form.errors))

    def test_mesma_ordem_em_outra_atividade_e_permitida(self):
        outra = Atividade.objects.create(
            titulo='Teste de cabos', objetivo='x', kit=self.kit
        )
        form = EtapaForm(data={
            'titulo': 'Testar', 'descricao': 'd', 'ordem': 1,
            'atividade': outra.id,
        })
        self.assertTrue(form.is_valid(), form.errors)


class CRUDCompletoTest(TestCase):
    """Cadastro, listagem, detalhes, edição e exclusão de cada módulo (como professor)."""

    def setUp(self):
        professor = User.objects.create_user('PROF1', password='senhaforte123')
        Perfil.objects.create(
            usuario=professor, matricula='PROF1', tipo_usuario='professor'
        )
        self.client.login(username='PROF1', password='senhaforte123')

        self.categoria = Categoria.objects.create(nome='Cabos')
        self.equipamento = Equipamento.objects.create(
            nome='Cabo CAT6', categoria=self.categoria, quantidade=10
        )
        self.kit = Kit.objects.create(nome='Kit Ethernet')
        self.atividade = Atividade.objects.create(
            titulo='Montagem de cabos', objetivo='o', kit=self.kit
        )
        self.etapa = Etapa.objects.create(
            titulo='Separar materiais', descricao='d', ordem=1,
            atividade=self.atividade
        )

    def test_categoria(self):
        self.assertEqual(self.client.get(reverse('lista_categorias')).status_code, 200)
        self.assertEqual(self.client.get(reverse('detalhes_categoria', args=[self.categoria.id])).status_code, 200)
        self.client.post(reverse('nova_categoria'), {'nome': 'Ferramentas', 'descricao': ''})
        self.assertTrue(Categoria.objects.filter(nome='Ferramentas').exists())
        self.client.post(reverse('editar_categoria', args=[self.categoria.id]), {'nome': 'Cabos e Conectores', 'descricao': ''})
        self.categoria.refresh_from_db()
        self.assertEqual(self.categoria.nome, 'Cabos e Conectores')
        self.client.post(reverse('excluir_categoria', args=[self.categoria.id]))
        self.assertFalse(Categoria.objects.filter(id=self.categoria.id).exists())

    def test_equipamento(self):
        self.assertEqual(self.client.get(reverse('lista_equipamentos')).status_code, 200)
        self.assertEqual(self.client.get(reverse('detalhes_equipamento', args=[self.equipamento.id])).status_code, 200)
        self.client.post(reverse('novo_equipamento'), {
            'nome': 'Alicate', 'descricao': 'd', 'quantidade': 5,
            'unidade_medida': 'UN', 'categoria': self.categoria.id,
        })
        self.assertTrue(Equipamento.objects.filter(nome='Alicate').exists())
        self.client.post(reverse('editar_equipamento', args=[self.equipamento.id]), {
            'nome': 'Cabo CAT6 azul', 'descricao': 'd', 'quantidade': 12,
            'unidade_medida': 'UN', 'categoria': self.categoria.id,
        })
        self.equipamento.refresh_from_db()
        self.assertEqual(self.equipamento.nome, 'Cabo CAT6 azul')
        self.client.post(reverse('excluir_equipamento', args=[self.equipamento.id]))
        self.assertFalse(Equipamento.objects.filter(id=self.equipamento.id).exists())

    def test_kit(self):
        self.assertEqual(self.client.get(reverse('lista_kits')).status_code, 200)
        self.assertEqual(self.client.get(reverse('detalhes_kit', args=[self.kit.id])).status_code, 200)
        self.client.post(reverse('novo_kit'), {
            'nome': 'Kit Fibra', 'descricao': 'd',
            'equipamentos': [self.equipamento.id],
            f'quantidade_{self.equipamento.id}': 2,
        })
        novo = Kit.objects.get(nome='Kit Fibra')
        self.assertEqual(ItemKit.objects.get(kit=novo).quantidade, 2)
        self.client.post(reverse('editar_kit', args=[self.kit.id]), {'nome': 'Kit Ethernet 2', 'descricao': 'd'})
        self.kit.refresh_from_db()
        self.assertEqual(self.kit.nome, 'Kit Ethernet 2')
        self.client.post(reverse('excluir_kit', args=[self.kit.id]))
        self.assertFalse(Kit.objects.filter(id=self.kit.id).exists())

    def test_atividade(self):
        self.assertEqual(self.client.get(reverse('lista_atividades')).status_code, 200)
        self.assertEqual(self.client.get(reverse('detalhes_atividade', args=[self.atividade.id])).status_code, 200)
        dados = {'titulo': 'Teste de cabos', 'objetivo': 'o', 'descricao': 'd',
                 'organizacao': 'duplas', 'produto_esperado': 'p', 'kit': self.kit.id}
        self.client.post(reverse('nova_atividade'), dados)
        self.assertTrue(Atividade.objects.filter(titulo='Teste de cabos').exists())
        self.client.post(reverse('editar_atividade', args=[self.atividade.id]), {**dados, 'titulo': 'Montagem de cabos Ethernet'})
        self.atividade.refresh_from_db()
        self.assertEqual(self.atividade.titulo, 'Montagem de cabos Ethernet')
        self.client.post(reverse('excluir_atividade', args=[self.atividade.id]))
        self.assertFalse(Atividade.objects.filter(id=self.atividade.id).exists())

    def test_etapa(self):
        self.assertEqual(self.client.get(reverse('lista_etapas')).status_code, 200)
        self.assertEqual(self.client.get(reverse('detalhes_etapa', args=[self.etapa.id])).status_code, 200)
        self.client.post(reverse('nova_etapa'), {'titulo': 'Crimpar', 'descricao': 'd', 'ordem': 2, 'atividade': self.atividade.id})
        self.assertTrue(Etapa.objects.filter(titulo='Crimpar').exists())
        self.client.post(reverse('editar_etapa', args=[self.etapa.id]), {'titulo': 'Separar', 'descricao': 'd', 'ordem': 1, 'atividade': self.atividade.id})
        self.etapa.refresh_from_db()
        self.assertEqual(self.etapa.titulo, 'Separar')
        self.client.post(reverse('excluir_etapa', args=[self.etapa.id]))
        self.assertFalse(Etapa.objects.filter(id=self.etapa.id).exists())


class BotoesPorPerfilTest(TestCase):
    """Aluno visualiza o conteúdo, mas não vê botões de cadastro, edição ou exclusão."""

    def setUp(self):
        self.categoria = Categoria.objects.create(nome='Cabos')
        self.kit = Kit.objects.create(nome='Kit Ethernet')
        self.atividade = Atividade.objects.create(
            titulo='Montagem de cabos', objetivo='o', kit=self.kit
        )
        self.etapa = Etapa.objects.create(
            titulo='Separar', descricao='d', ordem=1, atividade=self.atividade
        )
        aluno = User.objects.create_user('GBI12345', password='senhaforte123')
        Perfil.objects.create(
            usuario=aluno, matricula='GBI12345', tipo_usuario='aluno', semestre=3
        )
        self.client.login(username='GBI12345', password='senhaforte123')

    def _nao_mostra_acoes(self, url):
        resposta = self.client.get(url)
        self.assertEqual(resposta.status_code, 200)
        conteudo = resposta.content.decode()
        for trecho in ['/editar/', '/excluir/', '/nova/', '/novo/', '/adicionar/']:
            self.assertNotIn(trecho, conteudo, f'{trecho} apareceu para o aluno em {url}')

    def test_aluno_nao_ve_botoes_nas_listas(self):
        for url in [reverse('lista_categorias'), reverse('lista_equipamentos'),
                    reverse('lista_kits'), reverse('lista_atividades'),
                    reverse('lista_etapas')]:
            self._nao_mostra_acoes(url)

    def test_aluno_nao_ve_botoes_nos_detalhes(self):
        for url in [reverse('detalhes_categoria', args=[self.categoria.id]),
                    reverse('detalhes_kit', args=[self.kit.id]),
                    reverse('detalhes_atividade', args=[self.atividade.id]),
                    reverse('detalhes_etapa', args=[self.etapa.id])]:
            self._nao_mostra_acoes(url)

    def test_professor_ve_botoes(self):
        professor = User.objects.create_user('PROF1', password='senhaforte123')
        Perfil.objects.create(
            usuario=professor, matricula='PROF1', tipo_usuario='professor'
        )
        self.client.login(username='PROF1', password='senhaforte123')
        conteudo = self.client.get(reverse('lista_categorias')).content.decode()
        self.assertIn('/editar/', conteudo)


class LoginLogoutAutomatizadoTest(TestCase):

    def setUp(self):
        aluno = User.objects.create_user('GBI12345', password='senhaforte123')
        Perfil.objects.create(
            usuario=aluno, matricula='GBI12345', tipo_usuario='aluno', semestre=3
        )
        professor = User.objects.create_user('PROF1', password='senhaforte123')
        Perfil.objects.create(
            usuario=professor, matricula='PROF1', tipo_usuario='professor'
        )
        User.objects.create_user('admin', password='senhaforte123', is_staff=True)

    def _login_aluno(self, matricula='GBI12345', senha='senhaforte123'):
        return self.client.post(reverse('login'), {
            'matricula_aluno': matricula,
            'senha_aluno': senha,
        })

    def _login_professor(self, matricula='PROF1', senha='senhaforte123'):
        return self.client.post(reverse('login'), {
            'matricula_professor': matricula,
            'senha_professor': senha,
        })

    def test_login_aluno_com_dados_corretos(self):
        resposta = self._login_aluno()
        self.assertRedirects(resposta, reverse('painel_aluno'))
        self.assertIn('_auth_user_id', self.client.session)

    def test_login_professor_com_dados_corretos(self):
        resposta = self._login_professor()
        self.assertRedirects(resposta, reverse('configuracoes_professor'))
        self.assertIn('_auth_user_id', self.client.session)

    def test_login_com_senha_errada_nao_autentica(self):
        resposta = self._login_aluno(senha='senhaerrada')
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'Matrícula ou senha inválida.')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_login_com_matricula_inexistente_nao_autentica(self):
        resposta = self._login_aluno(matricula='NAOEXISTE')
        self.assertContains(resposta, 'Matrícula ou senha inválida.')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_login_com_campos_vazios_nao_autentica(self):
        resposta = self._login_aluno(matricula='', senha='')
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertEqual(resposta.status_code, 200)

    def test_aluno_nao_entra_pela_aba_de_professor(self):
        resposta = self._login_professor(matricula='GBI12345')
        self.assertContains(resposta, 'Matrícula ou senha inválida.')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_administrador_e_levado_as_solicitacoes(self):
        resposta = self.client.post(reverse('login'), {
            'matricula_professor': 'admin',
            'senha_professor': 'senhaforte123',
        })
        self.assertRedirects(resposta, reverse('painel_administrativo'))

    def test_pagina_protegida_acessivel_depois_do_login(self):
        self._login_aluno()
        self.assertEqual(self.client.get(reverse('lista_categorias')).status_code, 200)

    def test_logout_redireciona_para_login_com_mensagem(self):
        from django.contrib.messages import get_messages
        self._login_aluno()
        resposta = self.client.post(reverse('logout'))
        self.assertRedirects(resposta, reverse('login'))
        mensagens = [str(m) for m in get_messages(resposta.wsgi_request)]
        self.assertIn('Você saiu da sua conta.', mensagens)

    def test_logout_por_get_nao_e_permitido(self):
        self._login_aluno()
        resposta = self.client.get(reverse('logout'))
        self.assertEqual(resposta.status_code, 405)
        self.assertIn('_auth_user_id', self.client.session)

    def test_pagina_protegida_bloqueada_depois_do_logout(self):
        self._login_aluno()
        self.client.post(reverse('logout'))
        resposta = self.client.get(reverse('lista_categorias'))
        self.assertEqual(resposta.status_code, 302)
        self.assertIn(reverse('login'), resposta.url)

    def test_visitante_que_tenta_sair_nao_quebra(self):
        resposta = self.client.post(reverse('logout'))
        self.assertEqual(resposta.status_code, 302)
