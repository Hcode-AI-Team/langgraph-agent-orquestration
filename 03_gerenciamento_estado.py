"""
===========================================
ARQUIVO 3: GERENCIAMENTO DE ESTADO
===========================================

Este arquivo demonstra:
- Pydantic BaseModel para estado customizado
- Reducers e Annotated para acumulação de dados
- Checkpointing com MemorySaver
- Recuperação de estado entre execuções
- Thread IDs para múltiplas conversas
- State Pattern para transições controladas

Autor: Tutorial Didático LangGraph
"""

import os
from typing import Annotated
from operator import add
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.checkpoint.memory import MemorySaver

# Carregar variáveis de ambiente (override=True força reload)
load_dotenv(override=True)


# ===========================================
# CONCEITO 1: Estado com Reducers (Pydantic + Annotated)
# ===========================================

class EstadoComReducers(BaseModel):
    """
    Estado customizado com Pydantic que demonstra o uso de reducers.
    
    Reducers controlam COMO os valores são atualizados:
    - Sem reducer: substitui o valor
    - Com reducer: combina valores (ex: soma, concatena, adiciona à lista)
    
    Pydantic + Annotated permite validação E comportamento customizado.
    """
    # Campo simples - cada update substitui o valor anterior
    usuario: str = Field(description="Nome do usuário")
    
    # Campo com reducer 'add' - acumula valores (soma para números)
    pontuacao: Annotated[int, add] = Field(default=0, description="Pontuação acumulada")
    
    # Lista com reducer lambda - adiciona novos itens sem duplicar
    acoes: Annotated[list[str], lambda x, y: x + y] = Field(
        default_factory=list, 
        description="Lista de ações executadas"
    )
    
    # Contador de interações
    num_interacoes: Annotated[int, add] = Field(
        default=0, 
        description="Número total de interações"
    )


def exemplo_reducers():
    """Demonstra como reducers funcionam no estado."""
    
    def acao_1(state: EstadoComReducers):
        """Primeira ação - adiciona pontos e registra ação."""
        return {
            "pontuacao": 10,  # Será SOMADO ao valor atual
            "acoes": ["Iniciou jogo"],  # Será CONCATENADO à lista
            "num_interacoes": 1  # Será SOMADO
        }
    
    def acao_2(state: EstadoComReducers):
        """Segunda ação - adiciona mais pontos."""
        return {
            "pontuacao": 25,  # Somado: 10 + 25 = 35
            "acoes": ["Completou fase 1"],
            "num_interacoes": 1
        }
    
    def acao_3(state: EstadoComReducers):
        """Terceira ação - bônus."""
        return {
            "pontuacao": 15,  # Somado: 35 + 15 = 50
            "acoes": ["Coletou bônus"],
            "num_interacoes": 1
        }
    
    # Construir grafo
    grafo = StateGraph(EstadoComReducers)
    grafo.add_node("acao_1", acao_1)
    grafo.add_node("acao_2", acao_2)
    grafo.add_node("acao_3", acao_3)
    
    grafo.add_edge(START, "acao_1")
    grafo.add_edge("acao_1", "acao_2")
    grafo.add_edge("acao_2", "acao_3")
    grafo.add_edge("acao_3", END)
    
    app = grafo.compile()
    
    # Executar
    resultado = app.invoke({
        "usuario": "João",
        "pontuacao": 0,
        "acoes": [],
        "num_interacoes": 0
    })
    
    print("=" * 50)
    print("EXEMPLO 1: Reducers com Pydantic")
    print("=" * 50)
    print(f"\n👤 Usuário: {resultado['usuario']}")
    print(f"🎯 Pontuação Total: {resultado['pontuacao']}")
    print(f"🔢 Número de Interações: {resultado['num_interacoes']}")
    print(f"\n📋 Histórico de Ações:")
    for i, acao in enumerate(resultado['acoes'], 1):
        print(f"   {i}. {acao}")
    print(f"\n💡 Com Pydantic: validação automática + reducers!")
    print()


# ===========================================
# CONCEITO 2: Checkpointing (Persistência)
# ===========================================

def exemplo_checkpointing():
    """
    Demonstra como salvar e recuperar o estado entre execuções.
    Essencial para:
    - Pausar e retomar conversas
    - Manter histórico de múltiplas sessões
    - Recuperar de falhas
    """
    
    def chatbot_node(state: MessagesState):
        """Nó do chatbot que responde mensagens."""
        llm = ChatOpenAI(
            model="gpt-4o",
            temperature=0.7,
            api_key=os.getenv("OPENAI_API_KEY")
        )
        
        response = llm.invoke(state["messages"])
        return {"messages": [response]}
    
    # Construir grafo
    grafo = StateGraph(MessagesState)
    grafo.add_node("chatbot", chatbot_node)
    grafo.add_edge(START, "chatbot")
    grafo.add_edge("chatbot", END)
    
    # IMPORTANTE: Adicionar checkpointer para persistência
    memory = MemorySaver()
    app = grafo.compile(checkpointer=memory)
    
    print("=" * 50)
    print("EXEMPLO 2: Checkpointing")
    print("=" * 50)
    
    # Thread ID identifica a conversa
    config = {"configurable": {"thread_id": "conversa_001"}}
    
    # Primeira mensagem
    print("\n💬 PRIMEIRA INTERAÇÃO:")
    resultado_1 = app.invoke(
        {"messages": [{"role": "user", "content": "Olá! Meu nome é Maria."}]},
        config=config
    )
    print(f"🤖 {resultado_1['messages'][-1].content}")
    
    # Segunda mensagem - o agente LEMBRA da conversa anterior!
    print("\n💬 SEGUNDA INTERAÇÃO (mesma thread):")
    resultado_2 = app.invoke(
        {"messages": [{"role": "user", "content": "Qual é o meu nome?"}]},
        config=config
    )
    print(f"🤖 {resultado_2['messages'][-1].content}")
    
    # Nova thread - nova conversa
    print("\n💬 NOVA CONVERSA (thread diferente):")
    config_nova = {"configurable": {"thread_id": "conversa_002"}}
    resultado_3 = app.invoke(
        {"messages": [{"role": "user", "content": "Qual é o meu nome?"}]},
        config=config_nova
    )
    print(f"🤖 {resultado_3['messages'][-1].content}")
    
    print("\n📝 OBSERVAÇÃO:")
    print("   - Thread 001: O agente lembrou o nome 'Maria'")
    print("   - Thread 002: O agente não sabe o nome (conversa nova)")
    print()


# ===========================================
# CONCEITO 3: State Pattern (Máquina de Estados com Pydantic)
# ===========================================

class EstadoPedido(BaseModel):
    """
    Estado de um pedido de compra com validação Pydantic.
    Demonstra State Pattern para transições controladas.
    """
    pedido_id: str = Field(description="ID único do pedido")
    status: str = Field(
        default="novo",
        description="Status atual: 'novo', 'processando', 'pago', 'enviado', 'entregue'"
    )
    itens: list[str] = Field(default_factory=list, description="Lista de itens do pedido")
    total: float = Field(ge=0, description="Valor total do pedido (>=0)")
    historico: Annotated[list[str], lambda x, y: x + y] = Field(
        default_factory=list,
        description="Histórico de transições de estado"
    )


def exemplo_state_pattern():
    """
    Demonstra State Pattern: transições controladas entre estados.
    Simula o ciclo de vida de um pedido.
    """
    
    def validar_pedido(state: EstadoPedido):
        """Transição: novo -> processando."""
        return {
            "status": "processando",
            "historico": ["✅ Pedido validado"]
        }
    
    def processar_pagamento(state: EstadoPedido):
        """Transição: processando -> pago. Usa atributo Pydantic."""
        return {
            "status": "pago",
            "historico": [f"💳 Pagamento processado: R${state.total:.2f}"]
        }
    
    def enviar_pedido(state: EstadoPedido):
        """Transição: pago -> enviado."""
        return {
            "status": "enviado",
            "historico": [f"📦 Pedido enviado com {len(state.itens)} itens"]
        }
    
    def entregar_pedido(state: EstadoPedido):
        """Transição: enviado -> entregue."""
        return {
            "status": "entregue",
            "historico": ["🎉 Pedido entregue com sucesso!"]
        }
    
    # Construir a máquina de estados
    grafo = StateGraph(EstadoPedido)
    
    # Adicionar estados (nós)
    grafo.add_node("validar", validar_pedido)
    grafo.add_node("pagar", processar_pagamento)
    grafo.add_node("enviar", enviar_pedido)
    grafo.add_node("entregar", entregar_pedido)
    
    # Definir transições permitidas
    grafo.add_edge(START, "validar")
    grafo.add_edge("validar", "pagar")
    grafo.add_edge("pagar", "enviar")
    grafo.add_edge("enviar", "entregar")
    grafo.add_edge("entregar", END)
    
    app = grafo.compile()
    
    # Executar o fluxo
    resultado = app.invoke({
        "pedido_id": "PED-12345",
        "status": "novo",
        "itens": ["Livro Python", "Teclado Mecânico", "Mouse"],
        "total": 450.00,
        "historico": []
    })
    
    print("=" * 50)
    print("EXEMPLO 3: State Pattern com Pydantic")
    print("=" * 50)
    print(f"\n📋 Pedido: {resultado['pedido_id']}")
    print(f"📊 Status Final: {resultado['status']}")
    print(f"💰 Total: R${resultado['total']:.2f}")
    print(f"\n🛒 Itens:")
    for item in resultado['itens']:
        print(f"   - {item}")
    print(f"\n📜 Histórico de Transições:")
    for evento in resultado['historico']:
        print(f"   {evento}")
    print(f"\n💡 Pydantic valida: total >= 0, tipos corretos, etc.")
    print()


# ===========================================
# CONCEITO 4: Recuperação de Estado
# ===========================================

def exemplo_recuperacao_estado():
    """
    Demonstra como recuperar checkpoints anteriores.
    Útil para:
    - Debugging (ver estado em cada etapa)
    - Desfazer ações (voltar a um checkpoint)
    - Análise de execuções
    """
    
    class EstadoContador(BaseModel):
        """Estado contador com Pydantic e reducers."""
        contador: Annotated[int, add] = Field(default=0, description="Contador acumulado")
        logs: Annotated[list[str], lambda x, y: x + y] = Field(
            default_factory=list,
            description="Logs de operações"
        )
    
    def incrementar(state: EstadoContador):
        novo_valor = state.contador + 1
        return {
            "contador": 1,
            "logs": [f"Incrementado para {novo_valor}"]
        }
    
    # Construir grafo com checkpointing
    grafo = StateGraph(EstadoContador)
    grafo.add_node("incrementar", incrementar)
    grafo.add_edge(START, "incrementar")
    grafo.add_edge("incrementar", END)
    
    memory = MemorySaver()
    app = grafo.compile(checkpointer=memory)
    
    print("=" * 50)
    print("EXEMPLO 4: Recuperação de Estado")
    print("=" * 50)
    
    config = {"configurable": {"thread_id": "contador_001"}}
    
    # Executar múltiplas vezes
    print("\n🔄 Executando incrementos...")
    for i in range(3):
        resultado = app.invoke(
            {"contador": 0, "logs": []},
            config=config
        )
        print(f"   Execução {i+1}: contador = {resultado['contador']}")
    
    # Recuperar histórico de checkpoints
    print("\n📚 Recuperando histórico de checkpoints:")
    checkpoints = list(app.get_state_history(config))
    
    print(f"\n   Total de checkpoints salvos: {len(checkpoints)}")
    print("\n   Estados salvos:")
    for i, checkpoint in enumerate(checkpoints[:5]):  # Mostrar últimos 5
        valores = checkpoint.values
        print(f"   {i+1}. Contador: {valores.get('contador', 0)}")
    print()


# ===========================================
# EXECUÇÃO DOS EXEMPLOS
# ===========================================

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("TUTORIAL: GERENCIAMENTO DE ESTADO")
    print("=" * 50 + "\n")
    
    # Exemplo 1: Reducers
    exemplo_reducers()
    
    # Exemplo 2 e 4: Checkpointing (apenas se API key estiver configurada)
    if os.getenv("OPENAI_API_KEY"):
        exemplo_checkpointing()
        exemplo_recuperacao_estado()
    else:
        print("⚠️  Exemplos 2 e 4 requerem OPENAI_API_KEY")
        print("   Configure no arquivo .env para executá-los\n")
    
    # Exemplo 3: State Pattern
    exemplo_state_pattern()
    
    print("\n" + "=" * 50)
    print("PRÓXIMO PASSO: 04_multiplos_agentes.py")
    print("=" * 50)
    print("Aprenda a criar múltiplos agentes especializados!")
    print()
