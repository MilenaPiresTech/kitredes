from django import forms
from .models import Categoria, Equipamento, Kit, ItemKit, Atividade, Etapa 


class CategoriaForm(forms.ModelForm):
    class Meta:
        model = Categoria
        fields = [
            'nome',
            'descricao',
        ]

        widgets = {
            'nome': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Nome da categoria'
                }
            ),
            'descricao': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Descrição da categoria'
                }
            ),
        }
       
    def clean_nome(self):
        nome = self.cleaned_data['nome']

        if len(nome.strip()) < 3:
            raise forms.ValidationError(
                'O nome deve possuir pelo menos 3 caracteres.'
            )

        if Categoria.objects.exclude(pk=self.instance.pk).filter(nome__iexact=nome.strip()).exists():
            raise forms.ValidationError(
                'Já existe uma categoria com esse nome.'
            )

        return nome


class EquipamentoForm(forms.ModelForm):
    class Meta:
        model = Equipamento
        fields = [
            'nome',
            'descricao',
            'quantidade',
            'unidade_medida',
            'imagem',
            'categoria',
        ]

        widgets = {
            'nome': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Nome do equipamento'
                }
            ),
            'descricao': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Descrição do equipamento'
                }
            ),
            'quantidade': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'min': 0
                }
            ),
            'unidade_medida': forms.Select(
                attrs={
                    'class': 'form-select'
                }
            ),
            'imagem': forms.ClearableFileInput(
                attrs={
                    'class': 'form-control'
                }
            ),
            'categoria': forms.Select(
                attrs={
                    'class': 'form-select'
                }
            ),
        }

    def clean_nome(self):
        nome = self.cleaned_data['nome']

        if len(nome.strip()) < 3:
            raise forms.ValidationError(
                'O nome deve possuir pelo menos 3 caracteres.'
            )

        return nome

    def clean_quantidade(self):
        quantidade = self.cleaned_data['quantidade']

        if quantidade < 0:
            raise forms.ValidationError(
                'A quantidade não pode ser negativa.'
            )

        return quantidade


class KitForm(forms.ModelForm):
    class Meta:
        model = Kit
        fields = [
            'nome',
            'descricao',
            'imagem',
        ]

        widgets = {
            'nome': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Nome do kit'
                }
            ),
            'descricao': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Descrição do kit'
                }
            ),
            'imagem': forms.ClearableFileInput(
                attrs={
                    'class': 'form-control'
                }
            ),
        }

    def clean_nome(self):
        nome = self.cleaned_data['nome']

        if len(nome.strip()) < 3:
            raise forms.ValidationError(
                'O nome deve possuir pelo menos 3 caracteres.'
            )

        if Kit.objects.exclude(pk=self.instance.pk).filter(nome__iexact=nome.strip()).exists():
            raise forms.ValidationError(
                'Já existe um kit com esse nome.'
            )

        return nome


class ItemKitForm(forms.ModelForm):
    class Meta:
        model = ItemKit
        fields = [
            'equipamento',
            'quantidade',
        ]

        widgets = {
            'equipamento': forms.Select(
                attrs={
                    'class': 'form-select'
                }
            ),
            'quantidade': forms.NumberInput(
                attrs={
                    'class': 'form-control',
                    'min': 1
                }
            ),
        }

    def __init__(self, *args, kit=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.kit = kit or getattr(self.instance, 'kit', None)

    def clean_quantidade(self):
        quantidade = self.cleaned_data['quantidade']

        if quantidade < 1:
            raise forms.ValidationError(
                'A quantidade deve ser maior que zero.'
            )

        return quantidade

    def clean_equipamento(self):
        equipamento = self.cleaned_data['equipamento']

        if self.kit:
            ja_existe = ItemKit.objects.filter(
                kit=self.kit,
                equipamento=equipamento
            ).exclude(pk=self.instance.pk).exists()

            if ja_existe:
                raise forms.ValidationError(
                    'Esse equipamento já está nesse kit.'
                )

        return equipamento
    

class AtividadeForm(forms.ModelForm):
    class Meta:
        model = Atividade
        fields = [
            'titulo',
            'objetivo',
            'descricao',
            'organizacao',
            'produto_esperado',
            'kit',
        ]

        widgets = {
            'titulo': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Título da atividade'
                }
            ),
            'objetivo': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Objetivo da atividade'
                }
            ),
            'descricao': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 5,
                    'placeholder': 'Descrição da atividade'
                }
            ),
            'organizacao': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Ex.: grupos de 4 alunos'
                }
            ),
            'produto_esperado': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'rows': 4,
                    'placeholder': 'Produto esperado ao final da atividade'
                }
            ),
            'kit': forms.Select(
                attrs={
                    'class': 'form-select'
                }
            ),
        }

    def clean_titulo(self):
        titulo = self.cleaned_data['titulo']

        if len(titulo.strip()) < 5:
            raise forms.ValidationError(
                'O título deve possuir pelo menos 5 caracteres.'
            )

        return titulo.strip()
    

class EtapaForm(forms.ModelForm):
    class Meta:
        model = Etapa
        fields = [
            'titulo',
            'descricao',
            'ordem',
            'imagem',
            'atividade',
        ]

        widgets = {
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Título da etapa'
            }),
            'descricao': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Descrição da etapa'
            }),
            'ordem': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 1
            }),
            'imagem': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
            'atividade': forms.Select(attrs={
                'class': 'form-select'
            }),
        }

    def clean_titulo(self):
        titulo = self.cleaned_data['titulo']

        if len(titulo.strip()) < 3:
            raise forms.ValidationError(
                'O título deve possuir pelo menos 3 caracteres.'
            )

        return titulo.strip()

    def clean_ordem(self):
        ordem = self.cleaned_data['ordem']

        if ordem < 1:
            raise forms.ValidationError(
                'A ordem deve ser maior que zero.'
            )

        return ordem

    def clean(self):
        cleaned_data = super().clean()
        atividade = cleaned_data.get('atividade')
        ordem = cleaned_data.get('ordem')

        if atividade and ordem:
            ja_existe = Etapa.objects.filter(
                atividade=atividade,
                ordem=ordem
            ).exclude(pk=self.instance.pk).exists()

            if ja_existe:
                self.add_error(
                    'ordem',
                    'Já existe uma etapa com essa ordem nesta atividade.'
                )

        return cleaned_data
