"""
===========================================
ARQUIVO 1: FUNDAMENTOS DO LANGGRAPH
===========================================

Este arquivo introduz os conceitos fundamentais do LangGraph:
- O que é um StateGraph e por que usar grafos
- Nós (nodes) e arestas (edges)
- MessagesState vs Estado customizado com Pydantic
- Fluxo START -> nós -> END
- Compilação e invocação

Autor: Tutorial Didático LangGraph
"""

from typing import Annotated
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END, MessagesState


# ===========================================
# CONCEITO 1: MessagesState (Estado Padrão)
# ===========================================

def exemplo_messages_state():
    """
    MessagesState é o estado padrão do LangGraph para conversas.
    Ele mantém uma lista de mensagens automaticamente.
    """
    
    def node_saudacao(state: MessagesState):
        """
        Nó que adiciona uma mensagem de saudação.
        Recebe o estado atual e retorna as mudanças.
        """
        return {
            "messages": [
                {"role": "assistant", "content": "Olá! Bem-vindo ao LangGraph!"}
            ]
        }
    
    def node_despedida(state: MessagesState):
        """
        Nó que adiciona uma mensagem de despedida.
        """
        return {
            "messages": [
                {"role": "assistant", "content": "Até logo! Foi um prazer ajudar."}
            ]
        }
    
    # Criar o grafo
    grafo = StateGraph(MessagesState)
    
    # Adicionar nós ao grafo
    grafo.add_node("saudacao", node_saudacao)
    grafo.add_node("despedida", node_despedida)
    
    # Definir o fluxo: START -> saudacao -> despedida -> END
    grafo.add_edge(START, "saudacao")
    grafo.add_edge("saudacao", "despedida")
    grafo.add_edge("despedida", END)
    
    # Compilar o grafo (transforma em executável)
    app = grafo.compile()
    
    # Executar o grafo
    resultado = app.invoke({
        "messages": [{"role": "user", "content": "Olá!"}]
    })
    
    print("=" * 50)
    print("EXEMPLO 1: MessagesState")
    print("=" * 50)
    print("\nMensagens finais:")
    for msg in resultado["messages"]:
        # Mensagens do LangGraph são objetos, não dicts
        role = getattr(msg, 'type', getattr(msg, 'role', 'unknown'))
        content = getattr(msg, 'content', str(msg))
        print(f"  {role}: {content}")
    print()


# ===========================================
# CONCEITO 2: Estado Customizado com Pydantic
# ===========================================

class EstadoCustomizado(BaseModel):
    """
    Estado customizado com campos específicos usando Pydantic.
    
    Vantagens do Pydantic:
    - Validação automática de tipos
    - Documentação integrada com Field
    - Serialização/deserialização facilitada
    - Melhor IDE support (autocomplete)
    """
    nome_usuario: str = Field(description="Nome do usuário")
    contador: int = Field(default=0, description="Contador incremental")
    historico: list[str] = Field(default_factory=list, description="Histórico de eventos")


def exemplo_estado_customizado():
    """
    Demonstra como criar e usar um estado customizado com Pydantic.
    """
    
    def node_incrementar(state: EstadoCustomizado):
        """
        Incrementa o contador e adiciona ao histórico.
        Com Pydantic, podemos acessar campos como atributos ou dict.
        """
        novo_contador = state.contador + 1
        return {
            "contador": novo_contador,
            "historico": state.historico + [f"Contador: {novo_contador}"]
        }
    
    def node_saudar(state: EstadoCustomizado):
        """
        Saúda o usuário pelo nome.
        """
        return {
            "historico": state.historico + [
                f"Olá, {state.nome_usuario}!"
            ]
        }
    
    # Criar o grafo com estado customizado Pydantic
    grafo = StateGraph(EstadoCustomizado)
    
    # Adicionar nós
    grafo.add_node("saudar", node_saudar)
    grafo.add_node("incrementar", node_incrementar)
    
    # Definir o fluxo
    grafo.add_edge(START, "saudar")
    grafo.add_edge("saudar", "incrementar")
    grafo.add_edge("incrementar", END)
    
    # Compilar
    app = grafo.compile()
    
    # Executar com estado inicial (Pydantic aceita dict ou modelo)
    resultado = app.invoke({
        "nome_usuario": "Maria",
        "contador": 0,
        "historico": []
    })
    
    print("=" * 50)
    print("EXEMPLO 2: Estado Customizado (Pydantic)")
    print("=" * 50)
    print(f"\nNome: {resultado['nome_usuario']}")
    print(f"Contador final: {resultado['contador']}")
    print("\nHistórico de eventos:")
    for evento in resultado["historico"]:
        print(f"  - {evento}")
    print()


# ===========================================
# CONCEITO 3: Múltiplos Caminhos
# ===========================================

def exemplo_multiplos_caminhos():
    """
    Demonstra um grafo com múltiplos caminhos paralelos usando Pydantic.
    
    IMPORTANTE: Quando múltiplos nós executam em paralelo e atualizam o mesmo campo,
    esse campo DEVE usar Annotated com um reducer. Caso contrário, LangGraph não 
    saberá como combinar os valores e gerará um erro.
    """
    
    class EstadoProcessamento(BaseModel):
        """Estado para processamento paralelo com validação."""
        dados: str = Field(description="Dados de entrada")
        processado_a: bool = Field(default=False, description="Flag de processamento A")
        processado_b: bool = Field(default=False, description="Flag de processamento B")
        
        # CRÍTICO: Campo atualizado por múltiplos nós paralelos precisa de reducer
        # lambda x, y: x + y concatena os valores
        resultado: Annotated[str, lambda x, y: x + y] = Field(
            default="",
            description="Resultado acumulado (usa reducer para updates paralelos)"
        )
    
    def processar_a(state: EstadoProcessamento):
        """Processa os dados no caminho A."""
        return {
            "processado_a": True,
            "resultado": " [Processado A]"  # O reducer vai concatenar
        }
    
    def processar_b(state: EstadoProcessamento):
        """Processa os dados no caminho B."""
        return {
            "processado_b": True,
            "resultado": " [Processado B]"  # O reducer vai concatenar
        }
    
    def combinar(state: EstadoProcessamento):
        """Combina os resultados de A e B."""
        return {
            "resultado": " [Combinado]"  # O reducer vai concatenar
        }
    
    # Criar o grafo
    grafo = StateGraph(EstadoProcessamento)
    
    # Adicionar nós
    grafo.add_node("processar_a", processar_a)
    grafo.add_node("processar_b", processar_b)
    grafo.add_node("combinar", combinar)
    
    # Definir múltiplos caminhos
    # Ambos processar_a e processar_b recebem do START
    grafo.add_edge(START, "processar_a")
    grafo.add_edge(START, "processar_b")
    
    # Ambos convergem para combinar
    grafo.add_edge("processar_a", "combinar")
    grafo.add_edge("processar_b", "combinar")
    
    # Combinar vai para END
    grafo.add_edge("combinar", END)
    
    # Compilar
    app = grafo.compile()
    
    # Executar
    resultado = app.invoke({
        "dados": "Entrada",
        "processado_a": False,
        "processado_b": False,
        "resultado": "Início"
    })
    
    print("=" * 50)
    print("EXEMPLO 3: Múltiplos Caminhos (Pydantic + Reducer)")
    print("=" * 50)
    print(f"\nDados: {resultado['dados']}")
    print(f"Processado A: {resultado['processado_a']}")
    print(f"Processado B: {resultado['processado_b']}")
    print(f"Resultado: {resultado['resultado']}")
    print("\n💡 Observação: O campo 'resultado' usa Annotated com reducer")
    print("   para permitir que múltiplos nós paralelos o atualizem!")
    print()


# ===========================================
# CONCEITO 4: Por que usar Grafos?
# ===========================================

def explicacao_vantagens_grafos():
    """
    Explica as vantagens de usar grafos para orquestração.
    """
    print("=" * 50)
    print("POR QUE USAR GRAFOS PARA AGENTES?")
    print("=" * 50)
    print("""
1. VISUALIZAÇÃO CLARA DO FLUXO
   - Fácil entender o caminho que os dados percorrem
   - Estrutura visual intuitiva (nós e arestas)

2. LOOPS E CICLOS
   - Agentes podem tentar novamente (retry)
   - Loops de raciocínio (pense -> aja -> avalie)
   - Não possível com pipelines lineares simples

3. DECISÕES CONDICIONAIS
   - Roteamento baseado em condições
   - Múltiplos caminhos possíveis
   - Adaptação dinâmica ao contexto

4. ESTADO PERSISTENTE
   - Mantém informações entre etapas
   - Histórico de conversas
   - Checkpointing (salvar e retomar)

5. COMPOSIÇÃO E MODULARIDADE
   - Nós reutilizáveis
   - Fácil adicionar/remover funcionalidades
   - Grafos podem conter sub-grafos

6. DEBUGGING E OBSERVABILIDADE
   - Cada etapa é isolada e testável
   - Fácil rastrear onde ocorrem problemas
   - Inspeção do estado em cada ponto
""")


# ===========================================
# EXECUÇÃO DOS EXEMPLOS
# ===========================================

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("TUTORIAL: FUNDAMENTOS DO LANGGRAPH")
    print("=" * 50 + "\n")
    
    # Executar todos os exemplos
    exemplo_messages_state()
    exemplo_estado_customizado()
    exemplo_multiplos_caminhos()
    explicacao_vantagens_grafos()
    
    print("\n" + "=" * 50)
    print("PRÓXIMO PASSO: 02_agente_com_ferramentas.py")
    print("=" * 50)
    print("Aprenda como criar um agente que pode usar ferramentas!")
    print()
