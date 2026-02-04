"""
===========================================
ARQUIVO 2: AGENTE COM FERRAMENTAS
===========================================

Este arquivo demonstra:
- Integração com OpenAI GPT-4o
- Criação de ferramentas (tools) com @tool decorator
- ToolNode para executar ferramentas
- Roteamento condicional (should_continue)
- Loop de raciocínio do agente (ReAct pattern)
- Registry Pattern para gerenciar ferramentas

Autor: Tutorial Didático LangGraph
"""

import os
import ast
import operator
from typing import Literal
from dotenv import load_dotenv

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode

# Carregar variáveis de ambiente (override=True força reload)
load_dotenv(override=True)


# ===========================================
# REGISTRY PATTERN: Gerenciador de Ferramentas
# ===========================================

class ToolRegistry:
    """
    Registry Pattern para gerenciar ferramentas de forma centralizada.
    Facilita adicionar, remover e listar ferramentas disponíveis.
    """
    
    def __init__(self):
        self._tools = {}
    
    def register(self, tool_func):
        """Registra uma ferramenta no registry."""
        self._tools[tool_func.name] = tool_func
        return tool_func
    
    def get_tool(self, name: str):
        """Obtém uma ferramenta pelo nome."""
        return self._tools.get(name)
    
    def get_all_tools(self) -> list:
        """Retorna todas as ferramentas registradas."""
        return list(self._tools.values())
    
    def list_tool_names(self) -> list[str]:
        """Lista os nomes de todas as ferramentas."""
        return list(self._tools.keys())


# Instância global do registry
tool_registry = ToolRegistry()


# ===========================================
# DEFINIÇÃO DE FERRAMENTAS
# ===========================================

@tool
def calculadora(expressao: str) -> str:
    """
    Calcula uma expressão matemática simples de forma SEGURA.
    
    Suporta: +, -, *, /, //, %, ** (potência)
    Apenas números e operadores matemáticos são permitidos.
    
    Args:
        expressao: Expressão matemática como string (ex: "2 + 2", "10 * 5", "2 ** 3")
    
    Returns:
        Resultado do cálculo como string
    """
    
    # Mapeamento de operadores seguros
    OPERADORES_SEGUROS = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,  # Negativo unário
    }
    
    def avaliar_node(node):
        """Avalia um nó da AST de forma segura."""
        if isinstance(node, ast.Constant):
            # ast.Constant é usado em Python 3.8+ para todos os valores literais
            return node.value
        elif isinstance(node, ast.BinOp):
            # Operação binária (ex: 2 + 3)
            left = avaliar_node(node.left)
            right = avaliar_node(node.right)
            op_type = type(node.op)
            if op_type not in OPERADORES_SEGUROS:
                raise ValueError(f"Operador não permitido: {op_type.__name__}")
            return OPERADORES_SEGUROS[op_type](left, right)
        elif isinstance(node, ast.UnaryOp):
            # Operação unária (ex: -5)
            operand = avaliar_node(node.operand)
            op_type = type(node.op)
            if op_type not in OPERADORES_SEGUROS:
                raise ValueError(f"Operador não permitido: {op_type.__name__}")
            return OPERADORES_SEGUROS[op_type](operand)
        else:
            raise ValueError(f"Tipo de nó não suportado: {type(node).__name__}")
    
    try:
        # Parse da expressão usando AST (Abstract Syntax Tree)
        tree = ast.parse(expressao, mode='eval')
        
        # Avaliar a expressão de forma segura
        resultado = avaliar_node(tree.body)
        
        return f"O resultado de {expressao} é {resultado}"
    
    except SyntaxError:
        return f"Erro de sintaxe na expressão: '{expressao}'"
    except ValueError as e:
        return f"Erro: {str(e)}"
    except ZeroDivisionError:
        return "Erro: Divisão por zero não é permitida"
    except Exception as e:
        return f"Erro ao calcular: {str(e)}"


@tool
def buscar_informacao(topico: str) -> str:
    """
    Simula uma busca por informações sobre um tópico.
    
    Args:
        topico: O assunto a ser pesquisado
    
    Returns:
        Informação sobre o tópico
    """
    # Base de conhecimento simulada
    base_conhecimento = {
        "python": "Python é uma linguagem de programação de alto nível, interpretada e de propósito geral.",
        "langgraph": "LangGraph é uma biblioteca para criar agentes de IA stateful usando grafos.",
        "openai": "OpenAI é uma empresa de pesquisa em inteligência artificial que criou o GPT.",
    }
    
    topico_lower = topico.lower()
    for chave, valor in base_conhecimento.items():
        if chave in topico_lower:
            return valor
    
    return f"Não encontrei informações específicas sobre '{topico}' na minha base de conhecimento."


@tool
def conversor_temperatura(valor: float, de_unidade: str, para_unidade: str) -> str:
    """
    Converte temperatura entre Celsius, Fahrenheit e Kelvin.
    
    Args:
        valor: Valor da temperatura
        de_unidade: Unidade de origem ('C', 'F', ou 'K')
        para_unidade: Unidade de destino ('C', 'F', ou 'K')
    
    Returns:
        Resultado da conversão
    """
    # Normalizar entrada
    de_unidade = de_unidade.upper()
    para_unidade = para_unidade.upper()
    
    # Converter para Celsius primeiro
    if de_unidade == 'C':
        celsius = valor
    elif de_unidade == 'F':
        celsius = (valor - 32) * 5/9
    elif de_unidade == 'K':
        celsius = valor - 273.15
    else:
        return f"Unidade '{de_unidade}' não reconhecida. Use C, F ou K."
    
    # Converter de Celsius para unidade de destino
    if para_unidade == 'C':
        resultado = celsius
    elif para_unidade == 'F':
        resultado = celsius * 9/5 + 32
    elif para_unidade == 'K':
        resultado = celsius + 273.15
    else:
        return f"Unidade '{para_unidade}' não reconhecida. Use C, F ou K."
    
    return f"{valor}°{de_unidade} = {resultado:.2f}°{para_unidade}"


# Registrar todas as ferramentas
tool_registry.register(calculadora)
tool_registry.register(buscar_informacao)
tool_registry.register(conversor_temperatura)


# ===========================================
# CONFIGURAÇÃO DO AGENTE
# ===========================================

def criar_agente_com_ferramentas():
    """
    Cria um agente que pode usar ferramentas para responder perguntas.
    """
    
    # Obter todas as ferramentas do registry
    tools = tool_registry.get_all_tools()
    
    # Criar o modelo de linguagem (LLM)
    llm = ChatOpenAI(
        model="gpt-4o",
        temperature=0,
        api_key=os.getenv("OPENAI_API_KEY")
    )
    
    # Vincular as ferramentas ao modelo
    llm_with_tools = llm.bind_tools(tools)
    
    # ===========================================
    # NÓ DO AGENTE
    # ===========================================
    
    def agent_node(state: MessagesState):
        """
        Nó principal do agente.
        Recebe mensagens e decide se precisa usar ferramentas.
        """
        # O LLM decide se precisa chamar ferramentas ou responder diretamente
        response = llm_with_tools.invoke(state["messages"])
        
        # Retornar a resposta (pode conter tool_calls)
        return {"messages": [response]}
    
    # ===========================================
    # FUNÇÃO DE ROTEAMENTO CONDICIONAL
    # ===========================================
    
    def should_continue(state: MessagesState) -> Literal["tools", "end"]:
        """
        Determina se o agente deve continuar usando ferramentas ou terminar.
        
        Esta é a função crucial que implementa o loop de raciocínio:
        - Se a última mensagem tem tool_calls -> vai para "tools"
        - Se não tem tool_calls -> vai para "end"
        """
        last_message = state["messages"][-1]
        
        # Verificar se o LLM quer usar alguma ferramenta
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        
        # Sem ferramentas -> terminar
        return "end"
    
    # ===========================================
    # CONSTRUIR O GRAFO
    # ===========================================
    
    # Criar o grafo
    workflow = StateGraph(MessagesState)
    
    # Adicionar nós
    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", ToolNode(tools))  # ToolNode executa as ferramentas
    
    # Definir o fluxo
    workflow.add_edge(START, "agent")
    
    # Adicionar roteamento condicional
    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",    # Se precisa de ferramentas -> vai para tools
            "end": END           # Se terminou -> vai para END
        }
    )
    
    # Após executar ferramentas, volta para o agente
    workflow.add_edge("tools", "agent")
    
    # Compilar o grafo
    app = workflow.compile()
    
    return app


# ===========================================
# FUNÇÕES AUXILIARES
# ===========================================

def exibir_ferramentas_disponiveis():
    """Exibe todas as ferramentas registradas."""
    print("\n" + "=" * 50)
    print("FERRAMENTAS DISPONÍVEIS NO REGISTRY")
    print("=" * 50)
    
    for tool_name in tool_registry.list_tool_names():
        tool_obj = tool_registry.get_tool(tool_name)
        print(f"\n📦 {tool_name}")
        print(f"   {tool_obj.description}")


def executar_agente(app, pergunta: str):
    """Executa o agente com uma pergunta e exibe o resultado."""
    print("\n" + "=" * 50)
    print(f"PERGUNTA: {pergunta}")
    print("=" * 50)
    
    # Invocar o agente
    resultado = app.invoke({
        "messages": [{"role": "user", "content": pergunta}]
    })
    
    # Exibir todas as mensagens
    print("\n🔄 HISTÓRICO DA EXECUÇÃO:\n")
    for i, msg in enumerate(resultado["messages"], 1):
        # Mensagens do LangGraph são objetos com type
        msg_type = getattr(msg, 'type', 'unknown')
        content = getattr(msg, 'content', '')
        
        if msg_type == "human":
            print(f"{i}. 👤 USUÁRIO:")
            print(f"   {content}\n")
        elif msg_type == "ai":
            # Verificar se tem tool_calls
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                print(f"{i}. 🤖 AGENTE (chamando ferramentas):")
                for tc in msg.tool_calls:
                    print(f"   🔧 {tc['name']}({tc['args']})")
                print()
            else:
                print(f"{i}. 🤖 AGENTE (resposta final):")
                print(f"   {content}\n")
        elif msg_type == "tool":
            print(f"{i}. 🛠️  FERRAMENTA:")
            print(f"   {content}\n")


# ===========================================
# EXEMPLOS DE USO
# ===========================================

if __name__ == "__main__":
    print("\n" + "=" * 50)
    print("TUTORIAL: AGENTE COM FERRAMENTAS")
    print("=" * 50)
    
    # Verificar se a API key está configurada
    if not os.getenv("OPENAI_API_KEY"):
        print("\n⚠️  ATENÇÃO: Configure a variável OPENAI_API_KEY no arquivo .env")
        print("Exemplo: OPENAI_API_KEY=sk-...")
        exit(1)
    
    # Exibir ferramentas disponíveis
    exibir_ferramentas_disponiveis()
    
    # Criar o agente
    print("\n🔧 Criando agente com ferramentas...")
    app = criar_agente_com_ferramentas()
    print("✅ Agente criado com sucesso!")
    
    # Exemplo 1: Usar calculadora
    executar_agente(
        app,
        "Quanto é 245 multiplicado por 18?"
    )
    
    # Exemplo 2: Buscar informação
    executar_agente(
        app,
        "O que é LangGraph?"
    )
    
    # Exemplo 3: Converter temperatura
    executar_agente(
        app,
        "Converta 25 graus Celsius para Fahrenheit"
    )
    
    # Exemplo 4: Múltiplas ferramentas
    executar_agente(
        app,
        "Me explique o que é Python e depois calcule 100 dividido por 4"
    )
    
    print("\n" + "=" * 50)
    print("PRÓXIMO PASSO: 03_gerenciamento_estado.py")
    print("=" * 50)
    print("Aprenda sobre estado customizado e checkpointing!")
    print()
