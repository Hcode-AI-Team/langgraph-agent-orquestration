"""
===========================================
ARQUIVO 5: ORQUESTRAÇÃO COMPLETA DE AGENTES
===========================================

Este arquivo demonstra os 3 tipos de orquestração:
1. SEQUENCIAL - Agentes executam em ordem fixa
2. PARALELO - Agentes executam simultaneamente
3. HIERÁRQUICO - Supervisor decide dinamicamente qual agente chamar

Design Patterns utilizados:
- Strategy Pattern: Diferentes estratégias de orquestração
- Factory Pattern: Reutilizado do arquivo anterior

Estados definidos com Pydantic para validação robusta.

Autor: Tutorial Didático LangGraph
"""

import os
from typing import Annotated, Literal
from operator import add
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.types import Send

# Importar AgentFactory do arquivo anterior
import sys
sys.path.append(os.path.dirname(__file__))

# Carregar variáveis de ambiente (override=True força reload)
load_dotenv(override=True)


# ===========================================
# ESTADO PARA ORQUESTRAÇÃO (Pydantic)
# ===========================================

class EstadoOrquestracao(BaseModel):
    """
    Estado para orquestração de múltiplos agentes com Pydantic.
    Inclui validação automática e documentação.
    """
    tarefa: str = Field(description="Tarefa a ser executada")
    resultado_researcher: str = Field(default="", description="Resultado do Researcher Agent")
    resultado_coder: str = Field(default="", description="Resultado do Coder Agent")
    resultado_final: str = Field(default="", description="Resultado final consolidado")
    historico: Annotated[list[str], add] = Field(
        default_factory=list,
        description="Histórico de execuções"
    )


# ===========================================
# SIMULAÇÃO DE AGENTES (versão simplificada)
# ===========================================

def agente_researcher_simples(pergunta: str) -> str:
    """Simula o Researcher Agent de forma simplificada."""
    llm = ChatOpenAI(model="gpt-4o", temperature=0.7, api_key=os.getenv("OPENAI_API_KEY"))
    
    system = """Você é um agente pesquisador. Forneça informações detalhadas e bem pesquisadas.
Seja conciso mas completo."""
    
    response = llm.invoke([
        SystemMessage(content=system),
        HumanMessage(content=pergunta)
    ])
    
    return response.content


def agente_coder_simples(pergunta: str) -> str:
    """Simula o Coder Agent de forma simplificada."""
    llm = ChatOpenAI(model="gpt-4o", temperature=0.7, api_key=os.getenv("OPENAI_API_KEY"))
    
    system = """Você é um agente programador. Forneça código limpo e bem comentado.
Explique decisões técnicas."""
    
    response = llm.invoke([
        SystemMessage(content=system),
        HumanMessage(content=pergunta)
    ])
    
    return response.content


def agente_supervisor_simples(tarefa: str, agentes_disponiveis: list[str]) -> str:
    """Supervisor que decide qual agente chamar."""
    llm = ChatOpenAI(model="gpt-4o", temperature=0, api_key=os.getenv("OPENAI_API_KEY"))
    
    system = f"""Você é um supervisor que coordena agentes especializados.

Agentes disponíveis:
- researcher: Especialista em pesquisa, análise e informações
- coder: Especialista em programação e código

Analise a tarefa e responda APENAS com o nome do agente mais adequado ou "FINISH" se a tarefa está completa.
Resposta deve ser: researcher, coder, ou FINISH"""
    
    response = llm.invoke([
        SystemMessage(content=system),
        HumanMessage(content=f"Tarefa: {tarefa}")
    ])
    
    decisao = response.content.strip().lower()
    
    if "researcher" in decisao:
        return "researcher"
    elif "coder" in decisao:
        return "coder"
    else:
        return "FINISH"


# ===========================================
# STRATEGY PATTERN: Estratégias de Orquestração
# ===========================================

class OrchestrationStrategy:
    """
    Classe base para estratégias de orquestração.
    Strategy Pattern permite trocar algoritmos de orquestração dinamicamente.
    """
    
    def executar(self, tarefa: str) -> dict:
        """Executa a estratégia de orquestração."""
        raise NotImplementedError


class OrquestracaoSequencial(OrchestrationStrategy):
    """
    ESTRATÉGIA 1: ORQUESTRAÇÃO SEQUENCIAL
    
    Os agentes executam em ordem fixa, um após o outro.
    Útil quando:
    - A saída de um agente é entrada do próximo
    - Há dependência clara entre tarefas
    - Ordem de execução é importante
    """
    
    def executar(self, tarefa: str) -> dict:
        """Executa agentes em sequência fixa."""
        
        def node_researcher(state: EstadoOrquestracao):
            print("   🔍 Researcher Agent executando...")
            resultado = agente_researcher_simples(state.tarefa)
            return {
                "resultado_researcher": resultado,
                "historico": ["✅ Researcher concluído"]
            }
        
        def node_coder(state: EstadoOrquestracao):
            print("   💻 Coder Agent executando...")
            # O coder pode usar o resultado do researcher (acesso via atributo Pydantic)
            pergunta = f"Com base nesta informação: '{state.resultado_researcher[:200]}...', {state.tarefa}"
            resultado = agente_coder_simples(pergunta)
            return {
                "resultado_coder": resultado,
                "historico": ["✅ Coder concluído"]
            }
        
        def node_finalizar(state: EstadoOrquestracao):
            print("   📝 Finalizando...")
            resultado_final = f"""
📊 RESULTADO DA ORQUESTRAÇÃO SEQUENCIAL:

1️⃣ RESEARCHER:
{state.resultado_researcher}

2️⃣ CODER:
{state.resultado_coder}
"""
            return {"resultado_final": resultado_final, "historico": ["✅ Finalizado"]}
        
        # Construir grafo sequencial
        grafo = StateGraph(EstadoOrquestracao)
        grafo.add_node("researcher", node_researcher)
        grafo.add_node("coder", node_coder)
        grafo.add_node("finalizar", node_finalizar)
        
        # Fluxo linear: START -> researcher -> coder -> finalizar -> END
        grafo.add_edge(START, "researcher")
        grafo.add_edge("researcher", "coder")
        grafo.add_edge("coder", "finalizar")
        grafo.add_edge("finalizar", END)
        
        app = grafo.compile()
        
        # Executar
        resultado = app.invoke({
            "tarefa": tarefa,
            "resultado_researcher": "",
            "resultado_coder": "",
            "resultado_final": "",
            "historico": []
        })
        
        return resultado


class OrquestracaoParalela(OrchestrationStrategy):
    """
    ESTRATÉGIA 2: ORQUESTRAÇÃO PARALELA
    
    Agentes executam simultaneamente.
    Útil quando:
    - Tarefas são independentes
    - Queremos reduzir tempo total de execução
    - Resultados precisam ser agregados
    """
    
    def executar(self, tarefa: str) -> dict:
        """Executa agentes em paralelo usando Send()."""
        
        # Estado para execução paralela com Pydantic
        class EstadoParalelo(BaseModel):
            """Estado para orquestração paralela."""
            tarefa: str = Field(description="Tarefa a executar")
            resultados: Annotated[list[str], lambda x, y: x + y] = Field(
                default_factory=list,
                description="Resultados dos agentes paralelos"
            )
            resultado_final: str = Field(default="", description="Resultado agregado")
        
        def node_iniciar(state: EstadoParalelo):
            """Inicia execução paralela."""
            print("   🚀 Iniciando execução paralela...")
            return state
        
        def node_researcher_paralelo(state: EstadoParalelo):
            """Researcher executando em paralelo."""
            print("   🔍 Researcher Agent (paralelo)...")
            resultado = agente_researcher_simples(state.tarefa)
            return {
                "resultados": [f"RESEARCHER:\n{resultado}"]
            }
        
        def node_coder_paralelo(state: EstadoParalelo):
            """Coder executando em paralelo."""
            print("   💻 Coder Agent (paralelo)...")
            resultado = agente_coder_simples(state.tarefa)
            return {
                "resultados": [f"CODER:\n{resultado}"]
            }
        
        def node_agregar(state: EstadoParalelo):
            """Agrega resultados paralelos."""
            print("   📊 Agregando resultados...")
            resultado_final = "📊 RESULTADO DA ORQUESTRAÇÃO PARALELA:\n\n"
            for i, res in enumerate(state.resultados, 1):
                resultado_final += f"{i}️⃣ {res}\n\n"
            return {"resultado_final": resultado_final}
        
        # Construir grafo paralelo
        grafo = StateGraph(EstadoParalelo)
        grafo.add_node("iniciar", node_iniciar)
        grafo.add_node("researcher", node_researcher_paralelo)
        grafo.add_node("coder", node_coder_paralelo)
        grafo.add_node("agregar", node_agregar)
        
        # Execução paralela: ambos saem de "iniciar"
        grafo.add_edge(START, "iniciar")
        grafo.add_edge("iniciar", "researcher")
        grafo.add_edge("iniciar", "coder")
        
        # Ambos convergem para "agregar"
        grafo.add_edge("researcher", "agregar")
        grafo.add_edge("coder", "agregar")
        grafo.add_edge("agregar", END)
        
        app = grafo.compile()
        
        # Executar
        resultado = app.invoke({
            "tarefa": tarefa,
            "resultados": [],
            "resultado_final": ""
        })
        
        return resultado


class OrquestracaoHierarquica(OrchestrationStrategy):
    """
    ESTRATÉGIA 3: ORQUESTRAÇÃO HIERÁRQUICA
    
    Supervisor decide dinamicamente qual agente chamar.
    Útil quando:
    - Roteamento depende do contexto
    - Agentes podem ser chamados múltiplas vezes
    - Necessário loop até completar tarefa
    """
    
    def executar(self, tarefa: str) -> dict:
        """Supervisor decide dinamicamente."""
        
        # Estado hierárquico (estende MessagesState com campos Pydantic)
        class EstadoHierarquico(MessagesState):
            proximo_agente: str = Field(default="", description="Próximo agente a executar")
            num_iteracoes: Annotated[int, add] = Field(
                default=0,
                description="Número de iterações executadas"
            )
        
        def node_supervisor(state: EstadoHierarquico):
            """Supervisor decide qual agente chamar."""
            print("   🎯 Supervisor analisando...")
            
            # Construir contexto
            historico = "\n".join([
                f"{getattr(m, 'type', 'unknown')}: {getattr(m, 'content', '')[:100]}..."
                for m in state["messages"][-3:]
            ])
            
            tarefa_completa = f"Tarefa original: {tarefa}\n\nHistórico:\n{historico}"
            
            decisao = agente_supervisor_simples(tarefa_completa, ["researcher", "coder"])
            
            print(f"   📋 Decisão: {decisao}")
            
            return {
                "proximo_agente": decisao,
                "num_iteracoes": 1
            }
        
        def node_researcher_hierarquico(state: EstadoHierarquico):
            """Researcher no modo hierárquico."""
            print("   🔍 Researcher Agent executando...")
            ultima_msg = state["messages"][-1].content if state["messages"] else tarefa
            resultado = agente_researcher_simples(ultima_msg)
            return {
                "messages": [{"role": "assistant", "content": f"[RESEARCHER] {resultado}"}]
            }
        
        def node_coder_hierarquico(state: EstadoHierarquico):
            """Coder no modo hierárquico."""
            print("   💻 Coder Agent executando...")
            ultima_msg = state["messages"][-1].content if state["messages"] else tarefa
            resultado = agente_coder_simples(ultima_msg)
            return {
                "messages": [{"role": "assistant", "content": f"[CODER] {resultado}"}]
            }
        
        def should_continue(state: EstadoHierarquico) -> Literal["researcher", "coder", "end"]:
            """Decide o próximo passo baseado na decisão do supervisor."""
            # Limite de segurança
            # Acessar como dict pois MessagesState não é Pydantic
            if state.get("num_iteracoes", 0) >= 3:
                return "end"
            
            proximo = state.get("proximo_agente", "FINISH")
            
            if proximo == "researcher":
                return "researcher"
            elif proximo == "coder":
                return "coder"
            else:
                return "end"
        
        # Construir grafo hierárquico
        grafo = StateGraph(EstadoHierarquico)
        grafo.add_node("supervisor", node_supervisor)
        grafo.add_node("researcher", node_researcher_hierarquico)
        grafo.add_node("coder", node_coder_hierarquico)
        
        # Fluxo: START -> supervisor -> [agente] -> supervisor (loop)
        grafo.add_edge(START, "supervisor")
        
        # Roteamento condicional do supervisor
        grafo.add_conditional_edges(
            "supervisor",
            should_continue,
            {
                "researcher": "researcher",
                "coder": "coder",
                "end": END
            }
        )
        
        # Agentes voltam para o supervisor
        grafo.add_edge("researcher", "supervisor")
        grafo.add_edge("coder", "supervisor")
        
        app = grafo.compile()
        
        # Executar
        resultado = app.invoke({
            "messages": [{"role": "user", "content": tarefa}],
            "proximo_agente": "",
            "num_iteracoes": 0
        })
        
        return resultado


# ===========================================
# ORQUESTRADOR PRINCIPAL
# ===========================================

class OrquestradorAgentes:
    """
    Orquestrador principal que permite escolher a estratégia.
    Demonstra o Strategy Pattern em ação.
    """
    
    def __init__(self):
        self.estrategias = {
            "sequencial": OrquestracaoSequencial(),
            "paralela": OrquestracaoParalela(),
            "hierarquica": OrquestracaoHierarquica()
        }
    
    def executar(self, tarefa: str, estrategia: str) -> dict:
        """
        Executa uma tarefa usando a estratégia especificada.
        
        Args:
            tarefa: Descrição da tarefa
            estrategia: "sequencial", "paralela" ou "hierarquica"
        
        Returns:
            Resultado da execução
        """
        if estrategia not in self.estrategias:
            raise ValueError(f"Estratégia '{estrategia}' não reconhecida")
        
        print(f"\n{'='*60}")
        print(f"🎭 ESTRATÉGIA: {estrategia.upper()}")
        print(f"📝 TAREFA: {tarefa}")
        print(f"{'='*60}\n")
        
        strategy = self.estrategias[estrategia]
        resultado = strategy.executar(tarefa)
        
        return resultado


# ===========================================
# EXEMPLOS DE USO
# ===========================================

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("TUTORIAL: ORQUESTRAÇÃO COMPLETA DE AGENTES")
    print("=" * 60)
    
    # Verificar API key
    if not os.getenv("OPENAI_API_KEY"):
        print("\n⚠️  ATENÇÃO: Configure OPENAI_API_KEY no arquivo .env")
        exit(1)
    
    # Criar orquestrador
    orquestrador = OrquestradorAgentes()
    
    # Tarefa de exemplo
    tarefa = "Explique o que é design pattern Factory e depois mostre um exemplo em Python"
    
    print("\n" + "=" * 60)
    print("DEMONSTRAÇÃO DOS 3 TIPOS DE ORQUESTRAÇÃO")
    print("=" * 60)
    
    # 1. SEQUENCIAL
    print("\n\n" + "🔹" * 30)
    print("1️⃣  ORQUESTRAÇÃO SEQUENCIAL")
    print("🔹" * 30)
    print("Agentes executam em ordem fixa: Researcher → Coder")
    
    resultado_seq = orquestrador.executar(tarefa, "sequencial")
    print(resultado_seq.get("resultado_final", ""))
    
    # 2. PARALELA
    print("\n\n" + "🔹" * 30)
    print("2️⃣  ORQUESTRAÇÃO PARALELA")
    print("🔹" * 30)
    print("Agentes executam simultaneamente e resultados são agregados")
    
    resultado_par = orquestrador.executar(tarefa, "paralela")
    print(resultado_par.get("resultado_final", ""))
    
    # 3. HIERÁRQUICA
    print("\n\n" + "🔹" * 30)
    print("3️⃣  ORQUESTRAÇÃO HIERÁRQUICA")
    print("🔹" * 30)
    print("Supervisor decide dinamicamente qual agente chamar")
    
    resultado_hier = orquestrador.executar(tarefa, "hierarquica")
    print("\n📊 RESULTADO DA ORQUESTRAÇÃO HIERÁRQUICA:")
    for msg in resultado_hier.get("messages", [])[-3:]:
        # Mensagens do LangGraph são objetos
        content = getattr(msg, 'content', str(msg))
        print(f"\n{content[:300]}...")
    
    # Resumo final
    print("\n\n" + "=" * 60)
    print("📚 RESUMO DOS PADRÕES DE ORQUESTRAÇÃO")
    print("=" * 60)
    print("""
1️⃣  SEQUENCIAL:
   ✅ Ordem fixa e previsível
   ✅ Saída de um é entrada do outro
   ❌ Mais lento (serial)
   
2️⃣  PARALELA:
   ✅ Mais rápido (execução simultânea)
   ✅ Bom para tarefas independentes
   ❌ Não há comunicação entre agentes
   
3️⃣  HIERÁRQUICA:
   ✅ Roteamento dinâmico e inteligente
   ✅ Supervisor coordena baseado em contexto
   ✅ Loop até completar tarefa
   ❌ Mais chamadas à LLM (custo maior)
""")
    
    print("\n" + "=" * 60)
    print("🎉 TUTORIAL COMPLETO!")
    print("=" * 60)
    print("""
Você aprendeu:
✅ Fundamentos do LangGraph (arquivo 01)
✅ Agentes com ferramentas (arquivo 02)
✅ Gerenciamento de estado (arquivo 03)
✅ Múltiplos agentes especializados (arquivo 04)
✅ 3 padrões de orquestração (arquivo 05)

🚀 Próximos passos:
- Experimente criar seus próprios agentes
- Combine diferentes padrões de orquestração
- Adicione mais ferramentas e especialidades
- Implemente checkpointing na orquestração
""")
    print()
