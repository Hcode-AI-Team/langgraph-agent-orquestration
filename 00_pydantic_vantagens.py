"""
===========================================
ARQUIVO 0: POR QUE USAR PYDANTIC?
===========================================

Este arquivo demonstra as vantagens de usar Pydantic BaseModel
ao invés de TypedDict para definir estados no LangGraph.

Pydantic oferece:
- Validação automática de tipos
- Documentação integrada
- Valores padrão com factory
- Serialização/deserialização
- Melhor experiência de desenvolvimento (IDE support)

Autor: Tutorial Didático LangGraph
"""

from pydantic import BaseModel, Field, validator, field_validator
from typing import Annotated
from operator import add


# ===========================================
# COMPARAÇÃO: TypedDict vs Pydantic
# ===========================================

print("=" * 60)
print("PYDANTIC vs TYPEDDICT - COMPARAÇÃO")
print("=" * 60)

# --- TypedDict (forma antiga) ---
print("\n❌ TypedDict (menos recursos):")
print("""
from typing import TypedDict

class Usuario(TypedDict):
    nome: str
    idade: int
    email: str
""")

# --- Pydantic (recomendado) ---
print("\n✅ Pydantic BaseModel (recomendado):")
print("""
from pydantic import BaseModel, Field

class Usuario(BaseModel):
    nome: str = Field(min_length=2, description="Nome completo")
    idade: int = Field(ge=0, le=150, description="Idade em anos")
    email: str = Field(pattern=r'^[\\w.-]+@[\\w.-]+\\.\\w+$')
""")


# ===========================================
# VANTAGEM 1: Validação Automática
# ===========================================

print("\n\n" + "=" * 60)
print("VANTAGEM 1: VALIDAÇÃO AUTOMÁTICA")
print("=" * 60)

class UsuarioValidado(BaseModel):
    """Usuário com validação automática de tipos e valores."""
    nome: str = Field(min_length=2, max_length=100, description="Nome completo")
    idade: int = Field(ge=0, le=150, description="Idade deve estar entre 0 e 150")
    email: str = Field(pattern=r'^[\w.-]+@[\w.-]+\.\w+$', description="Email válido")
    ativo: bool = Field(default=True, description="Usuário ativo no sistema")

# Exemplo válido
print("\n✅ Dados válidos:")
try:
    usuario1 = UsuarioValidado(
        nome="Maria Silva",
        idade=30,
        email="maria@example.com"
    )
    print(f"   {usuario1}")
    print(f"   Ativo: {usuario1.ativo}")
except Exception as e:
    print(f"   Erro: {e}")

# Exemplo inválido - idade negativa
print("\n❌ Dados inválidos (idade negativa):")
try:
    usuario2 = UsuarioValidado(
        nome="João",
        idade=-5,  # Inválido!
        email="joao@example.com"
    )
except Exception as e:
    print(f"   Erro detectado: {type(e).__name__}")
    print(f"   Pydantic validou automaticamente e rejeitou!")

# Exemplo inválido - email mal formatado
print("\n❌ Dados inválidos (email errado):")
try:
    usuario3 = UsuarioValidado(
        nome="Ana",
        idade=25,
        email="email-invalido"  # Inválido!
    )
except Exception as e:
    print(f"   Erro detectado: {type(e).__name__}")
    print(f"   Regex do email validou automaticamente!")


# ===========================================
# VANTAGEM 2: Valores Padrão Inteligentes
# ===========================================

print("\n\n" + "=" * 60)
print("VANTAGEM 2: VALORES PADRÃO E FACTORIES")
print("=" * 60)

class Configuracao(BaseModel):
    """Configuração com valores padrão inteligentes."""
    nome_projeto: str
    debug: bool = Field(default=False, description="Modo debug")
    max_tentativas: int = Field(default=3, ge=1, description="Número de tentativas")
    tags: list[str] = Field(default_factory=list, description="Tags do projeto")
    metadata: dict = Field(default_factory=dict, description="Metadados extras")

print("\n✅ Criando com valores padrão:")
config1 = Configuracao(nome_projeto="MeuProjeto")
print(f"   Debug: {config1.debug}")
print(f"   Max tentativas: {config1.max_tentativas}")
print(f"   Tags: {config1.tags}")

print("\n✅ Sobrescrevendo padrões:")
config2 = Configuracao(
    nome_projeto="ProjetoTeste",
    debug=True,
    max_tentativas=5,
    tags=["python", "langgraph"]
)
print(f"   Debug: {config2.debug}")
print(f"   Max tentativas: {config2.max_tentativas}")
print(f"   Tags: {config2.tags}")


# ===========================================
# VANTAGEM 3: Acesso por Atributo
# ===========================================

print("\n\n" + "=" * 60)
print("VANTAGEM 3: ACESSO POR ATRIBUTO (melhor IDE)")
print("=" * 60)

class Produto(BaseModel):
    """Produto com acesso facilitado."""
    codigo: str
    nome: str
    preco: float = Field(gt=0)
    estoque: int = Field(ge=0)

produto = Produto(
    codigo="PRD-001",
    nome="Teclado Mecânico",
    preco=299.90,
    estoque=15
)

print("\n✅ Acesso por atributo (autocomplete no IDE):")
print(f"   produto.nome = {produto.nome}")
print(f"   produto.preco = R${produto.preco:.2f}")
print(f"   produto.estoque = {produto.estoque}")

print("\n✅ Também funciona como dict:")
print(f"   produto['nome'] = {produto.model_dump()['nome']}")
print(f"   produto['preco'] = R${produto.model_dump()['preco']:.2f}")


# ===========================================
# VANTAGEM 4: Validadores Customizados
# ===========================================

print("\n\n" + "=" * 60)
print("VANTAGEM 4: VALIDADORES CUSTOMIZADOS")
print("=" * 60)

class Senha(BaseModel):
    """Senha com validação customizada."""
    valor: str = Field(min_length=8, description="Senha do usuário")
    
    @field_validator('valor')
    @classmethod
    def validar_senha_forte(cls, v):
        """Valida se a senha é forte."""
        if not any(c.isupper() for c in v):
            raise ValueError('Senha deve conter ao menos uma letra maiúscula')
        if not any(c.isdigit() for c in v):
            raise ValueError('Senha deve conter ao menos um número')
        return v

print("\n✅ Senha forte:")
try:
    senha1 = Senha(valor="SenhaForte123")
    print(f"   Senha aceita: {senha1.valor}")
except Exception as e:
    print(f"   Erro: {e}")

print("\n❌ Senha fraca (sem maiúscula):")
try:
    senha2 = Senha(valor="senhafraca123")
except Exception as e:
    print(f"   Erro: {e}")

print("\n❌ Senha fraca (sem número):")
try:
    senha3 = Senha(valor="SenhaFraca")
except Exception as e:
    print(f"   Erro: {e}")


# ===========================================
# VANTAGEM 5: Serialização/Deserialização
# ===========================================

print("\n\n" + "=" * 60)
print("VANTAGEM 5: SERIALIZAÇÃO FACILITADA")
print("=" * 60)

class Pedido(BaseModel):
    """Pedido com serialização automática."""
    id: str
    cliente: str
    itens: list[str]
    total: float
    status: str = "pendente"

pedido = Pedido(
    id="PED-001",
    cliente="João Silva",
    itens=["Item A", "Item B"],
    total=150.00
)

print("\n✅ Converter para dict:")
dict_pedido = pedido.model_dump()
print(f"   {dict_pedido}")

print("\n✅ Converter para JSON:")
json_pedido = pedido.model_dump_json(indent=2)
print(f"   {json_pedido}")

print("\n✅ Criar de dict:")
novo_pedido = Pedido(**dict_pedido)
print(f"   {novo_pedido}")


# ===========================================
# VANTAGEM 6: Pydantic + LangGraph (Reducers)
# ===========================================

print("\n\n" + "=" * 60)
print("VANTAGEM 6: PYDANTIC + LANGGRAPH (Reducers)")
print("=" * 60)

class EstadoJogo(BaseModel):
    """Estado de jogo com Pydantic + Annotated para reducers."""
    jogador: str
    pontuacao: Annotated[int, add] = Field(
        default=0,
        description="Pontuação acumulada (usa reducer 'add')"
    )
    nivel: int = Field(default=1, ge=1, le=100)
    conquistas: Annotated[list[str], lambda x, y: x + y] = Field(
        default_factory=list,
        description="Lista de conquistas (usa reducer lambda)"
    )

print("\nEstado inicial:")
estado = EstadoJogo(jogador="Maria")
print(f"   Jogador: {estado.jogador}")
print(f"   Pontuação: {estado.pontuacao}")
print(f"   Nível: {estado.nivel}")
print(f"   Conquistas: {estado.conquistas}")

print("\n✅ Vantagens:")
print("   1. Validação automática de tipos")
print("   2. Documentação com Field(description=...)")
print("   3. Valores padrão com default e default_factory")
print("   4. Reducer funciona perfeitamente com Annotated")
print("   5. Validação de constraints (ge=1, le=100)")


# ===========================================
# RESUMO FINAL
# ===========================================

print("\n\n" + "=" * 60)
print("📚 RESUMO: POR QUE USAR PYDANTIC?")
print("=" * 60)
print("""
✅ VANTAGENS DO PYDANTIC:

1. VALIDAÇÃO AUTOMÁTICA
   - Tipos checados em runtime
   - Constraints (min, max, pattern, etc)
   - Erros claros e informativos

2. VALORES PADRÃO INTELIGENTES
   - default para valores simples
   - default_factory para listas/dicts
   - Evita bugs com mutáveis

3. MELHOR EXPERIÊNCIA DE DEV
   - Autocomplete no IDE
   - Type hints funcionam perfeitamente
   - Documentação integrada

4. VALIDADORES CUSTOMIZADOS
   - @field_validator para lógica complexa
   - Validação de negócio no modelo
   - Reutilizável

5. SERIALIZAÇÃO FACILITADA
   - model_dump() → dict
   - model_dump_json() → JSON
   - Parse de JSON/dict automático

6. COMPATÍVEL COM LANGGRAPH
   - Funciona com Annotated + reducers
   - Mantém todos os benefícios
   - Mais robusto que TypedDict

7. DOCUMENTAÇÃO AUTOMÁTICA
   - Field(description=...) documenta campos
   - Gera schemas automaticamente
   - Facilita onboarding

❌ DESVANTAGENS DO TYPEDDICT:
   - Sem validação em runtime
   - Sem valores padrão
   - Sem validadores customizados
   - Acesso apenas por dict['key']
   - Menos recursos para debugging

🎯 CONCLUSÃO:
   Use Pydantic para estados robustos e profissionais!
""")

print("\n" + "=" * 60)
print("PRÓXIMO PASSO: 01_fundamentos_grafo.py")
print("=" * 60)
print("Veja Pydantic em ação nos exemplos do LangGraph!")
print()
