"""
===========================================
ARQUIVO 4: MÚLTIPLOS AGENTES ESPECIALIZADOS
===========================================

Este arquivo demonstra:
- Criação de múltiplos agentes com especialidades diferentes
- ResearcherAgent: especializado em pesquisa e análise
- CoderAgent: especializado em código e programação
- Factory Pattern para criar agentes de forma padronizada
- Ferramentas específicas por agente
- System prompts especializados

Autor: Tutorial Didático LangGraph
"""

import os
from typing import Literal
from dotenv import load_dotenv

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage
from langgraph.graph import StateGraph, MessagesState, START, END
from langgraph.prebuilt import ToolNode

# Carregar variáveis de ambiente (override=True força reload)
load_dotenv(override=True)


# ===========================================
# FERRAMENTAS DO RESEARCHER AGENT
# ===========================================

@tool
def buscar_artigos(topico: str) -> str:
    """
    Busca artigos e papers sobre um tópico.
    
    Args:
        topico: Assunto a pesquisar
    
    Returns:
        Lista de artigos encontrados
    """
    # Simulação de base de artigos
    artigos_db = {
        "machine learning": [
            "Deep Learning (Ian Goodfellow, 2016)",
            "Pattern Recognition and Machine Learning (Bishop, 2006)",
            "The Elements of Statistical Learning (Hastie et al., 2009)"
        ],
        "langgraph": [
            "LangGraph: Building Stateful Multi-Agent Workflows",
            "Agent Architectures with LangChain and LangGraph",
            "State Management in LLM Applications"
        ],
        "design patterns": [
            "Design Patterns: Elements of Reusable OO Software (Gang of Four)",
            "Head First Design Patterns (Freeman & Freeman)",
            "Refactoring: Improving the Design of Existing Code (Fowler)"
        ]
    }
    
    topico_lower = topico.lower()
    for chave, artigos in artigos_db.items():
        if chave in topico_lower:
            resultado = f"📚 Artigos sobre '{topico}':\n"
            for i, artigo in enumerate(artigos, 1):
                resultado += f"  {i}. {artigo}\n"
            return resultado
    
    return f"Não encontrei artigos específicos sobre '{topico}' na base de dados."


@tool
def analisar_dados(dados: str) -> str:
    """
    Analisa dados e fornece insights.
    
    Args:
        dados: Dados a serem analisados (formato texto)
    
    Returns:
        Análise dos dados
    """
    # Análise simulada
    num_palavras = len(dados.split())
    num_caracteres = len(dados)
    num_linhas = len(dados.split('\n'))
    
    analise = f"""
📊 ANÁLISE DOS DADOS:
   - Total de palavras: {num_palavras}
   - Total de caracteres: {num_caracteres}
   - Total de linhas: {num_linhas}
   - Média de palavras por linha: {num_palavras / max(num_linhas, 1):.1f}
   
💡 INSIGHTS:
   - Dados recebidos e processados com sucesso
   - Volume de informação: {'Alto' if num_palavras > 100 else 'Médio' if num_palavras > 50 else 'Baixo'}
"""
    return analise


@tool
def resumir_informacoes(texto: str, max_palavras: int = 50) -> str:
    """
    Resume um texto longo em formato conciso.
    
    Args:
        texto: Texto a ser resumido
        max_palavras: Número máximo de palavras no resumo
    
    Returns:
        Resumo do texto
    """
    palavras = texto.split()
    if len(palavras) <= max_palavras:
        return f"📝 Texto já está conciso ({len(palavras)} palavras):\n{texto}"
    
    resumo = ' '.join(palavras[:max_palavras]) + "..."
    return f"📝 Resumo ({max_palavras} palavras):\n{resumo}"


# ===========================================
# FERRAMENTAS DO CODER AGENT
# ===========================================

@tool
def gerar_codigo(linguagem: str, descricao: str) -> str:
    """
    Gera código em uma linguagem específica.
    
    Args:
        linguagem: Linguagem de programação (python, javascript, etc)
        descricao: Descrição do que o código deve fazer
    
    Returns:
        Código gerado
    """
    templates = {
        "python": """# Código Python
def funcao_exemplo():
    '''{}'''
    # Implementação aqui
    pass

if __name__ == "__main__":
    funcao_exemplo()
""",
        "javascript": """// Código JavaScript
function funcaoExemplo() {{
    // {}
    // Implementação aqui
}}

funcaoExemplo();
""",
        "java": """// Código Java
public class Exemplo {{
    // {}
    public static void main(String[] args) {{
        // Implementação aqui
    }}
}}
"""
    }
    
    template = templates.get(linguagem.lower(), "// Linguagem não suportada")
    return f"💻 Código gerado em {linguagem}:\n\n```{linguagem}\n{template.format(descricao)}\n```"


@tool
def revisar_codigo(codigo: str) -> str:
    """
    Revisa código e sugere melhorias.
    
    Args:
        codigo: Código a ser revisado
    
    Returns:
        Sugestões de melhoria
    """
    sugestoes = []
    
    # Análise simples do código
    if "def " in codigo or "function" in codigo:
        sugestoes.append("✅ Funções detectadas - boa modularização")
    else:
        sugestoes.append("⚠️ Considere dividir em funções para melhor organização")
    
    if "#" in codigo or "//" in codigo:
        sugestoes.append("✅ Comentários encontrados - código documentado")
    else:
        sugestoes.append("⚠️ Adicione comentários para melhor compreensão")
    
    if "class " in codigo:
        sugestoes.append("✅ Orientação a objetos - boa estrutura")
    
    if len(codigo) > 500:
        sugestoes.append("⚠️ Código extenso - considere refatorar em módulos menores")
    
    resultado = "🔍 REVISÃO DE CÓDIGO:\n\n"
    for sugestao in sugestoes:
        resultado += f"  {sugestao}\n"
    
    return resultado


@tool
def explicar_conceito_programacao(conceito: str) -> str:
    """
    Explica conceitos de programação.
    
    Args:
        conceito: Conceito a ser explicado
    
    Returns:
        Explicação do conceito
    """
    explicacoes = {
        "recursao": "Recursão é quando uma função chama a si mesma. Útil para problemas divididos em subproblemas similares.",
        "poo": "POO (Programação Orientada a Objetos) organiza código em objetos que combinam dados e comportamentos.",
        "async": "Programação assíncrona permite executar tarefas sem bloquear o programa, melhorando performance.",
        "design patterns": "Design Patterns são soluções reutilizáveis para problemas comuns de design de software.",
    }
    
    conceito_lower = conceito.lower()
    for chave, explicacao in explicacoes.items():
        if chave in conceito_lower:
            return f"📖 {conceito}:\n\n{explicacao}"
    
    return f"Conceito '{conceito}' não encontrado na base. Posso pesquisar mais informações."


# ===========================================
# FACTORY PATTERN: Criador de Agentes
# ===========================================

class AgentFactory:
    """
    Factory Pattern para criar agentes de forma padronizada.
    
    Benefícios:
    - Centraliza a lógica de criação de agentes
    - Facilita adicionar novos tipos de agentes
    - Mantém configuração consistente
    - Reutilização de código
    """
    
    @staticmethod
    def criar_agente(
        tipo: Literal["researcher", "coder"],
        model: str = "gpt-4o",
        temperature: float = 0.7
    ) -> tuple:
        """
        Cria um agente do tipo especificado.
        
        Args:
            tipo: Tipo do agente ("researcher" ou "coder")
            model: Modelo da OpenAI a usar
            temperature: Temperatura para geração (0-1)
        
        Returns:
            Tupla (app, tools, nome) onde:
            - app: Aplicação compilada do LangGraph
            - tools: Lista de ferramentas do agente
            - nome: Nome do agente
        """
        
        if tipo == "researcher":
            return AgentFactory._criar_researcher(model, temperature)
        elif tipo == "coder":
            return AgentFactory._criar_coder(model, temperature)
        else:
            raise ValueError(f"Tipo de agente '{tipo}' não reconhecido")
    
    @staticmethod
    def _criar_researcher(model: str, temperature: float):
        """Cria o Researcher Agent."""
        
        # System prompt especializado
        system_prompt = """Você é um AGENTE PESQUISADOR especializado em:
- Buscar e analisar informações
- Encontrar artigos e referências acadêmicas
- Processar e resumir grandes volumes de dados
- Fornecer insights baseados em análise

Seja objetivo e cite fontes quando disponíveis."""
        
        # Ferramentas específicas
        tools = [buscar_artigos, analisar_dados, resumir_informacoes]
        
        # Criar LLM
        llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=os.getenv("OPENAI_API_KEY")
        ).bind_tools(tools)
        
        # Nó do agente
        def researcher_node(state: MessagesState):
            # Adicionar system prompt se for a primeira mensagem
            messages = state["messages"]
            if not any(isinstance(m, SystemMessage) for m in messages):
                messages = [SystemMessage(content=system_prompt)] + messages
            
            response = llm.invoke(messages)
            return {"messages": [response]}
        
        # Roteamento
        def should_continue(state: MessagesState) -> Literal["tools", "end"]:
            last_message = state["messages"][-1]
            if hasattr(last_message, "tool_calls") and last_message.tool_calls:
                return "tools"
            return "end"
        
        # Construir grafo
        workflow = StateGraph(MessagesState)
        workflow.add_node("agent", researcher_node)
        workflow.add_node("tools", ToolNode(tools))
        
        workflow.add_edge(START, "agent")
        workflow.add_conditional_edges("agent", should_continue, {
            "tools": "tools",
            "end": END
        })
        workflow.add_edge("tools", "agent")
        
        app = workflow.compile()
        
        return app, tools, "Researcher Agent"
    
    @staticmethod
    def _criar_coder(model: str, temperature: float):
        """Cria o Coder Agent."""
        
        # System prompt especializado
        system_prompt = """Você é um AGENTE PROGRAMADOR especializado em:
- Gerar código limpo e eficiente
- Revisar e melhorar código existente
- Explicar conceitos de programação
- Aplicar design patterns e boas práticas

Sempre forneça código bem comentado e explicações claras."""
        
        # Ferramentas específicas
        tools = [gerar_codigo, revisar_codigo, explicar_conceito_programacao]
        
        # Criar LLM
        llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=os.getenv("OPENAI_API_KEY")
        ).bind_tools(tools)
        
        # Nó do agente
        def coder_node(state: MessagesState):
            messages = state["messages"]
            if not any(isinstance(m, SystemMessage) for m in messages):
                messages = [SystemMessage(content=system_prompt)] + messages
            
            response = llm.invoke(messages)
            return {"messages": [response]}
        
        # Roteamento
        def should_continue(state: MessagesState) -> Literal["tools", "end"]:
            last_message = state["messages"][-1]
            if hasattr(last_message, "tool_calls") and last_message.tool_calls:
                return "tools"
            return "end"
        
        # Construir grafo
        workflow = StateGraph(MessagesState)
        workflow.add_node("agent", coder_node)
        workflow.add_node("tools", ToolNode(tools))
        
        workflow.add_edge(START, "agent")
        workflow.add_conditional_edges("agent", should_continue, {
            "tools": "tools",
            "end": END
        })
        workflow.add_edge("tools", "agent")
        
        app = workflow.compile()
        
        return app, tools, "Coder Agent"


# ===========================================
# FUNÇÕES AUXILIARES
# ===========================================

def testar_agente(app, nome: str, tools: list, pergunta: str):
    """Testa um agente com uma pergunta."""
    print("\n" + "=" * 60)
    print(f"🤖 AGENTE: {nome}")
    print("=" * 60)
    print(f"\n❓ PERGUNTA: {pergunta}")
    print("\n🔧 Ferramentas disponíveis:")
    for tool in tools:
        print(f"   - {tool.name}")
    
    # Executar
    resultado = app.invoke({
        "messages": [{"role": "user", "content": pergunta}]
    })
    
    # Mostrar resposta final
    print("\n💬 RESPOSTA:")
    ultima_msg = resultado["messages"][-1]
    print(f"   {ultima_msg.content}")
    print()


# ===========================================
# EXEMPLOS DE USO
# ===========================================

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("TUTORIAL: MÚLTIPLOS AGENTES ESPECIALIZADOS")
    print("=" * 60)
    
    # Verificar API key
    if not os.getenv("OPENAI_API_KEY"):
        print("\n⚠️  ATENÇÃO: Configure OPENAI_API_KEY no arquivo .env")
        exit(1)
    
    print("\n🏭 Usando FACTORY PATTERN para criar agentes...")
    
    # Criar Researcher Agent
    print("\n1️⃣ Criando Researcher Agent...")
    researcher_app, researcher_tools, researcher_nome = AgentFactory.criar_agente("researcher")
    print(f"   ✅ {researcher_nome} criado com {len(researcher_tools)} ferramentas")
    
    # Criar Coder Agent
    print("\n2️⃣ Criando Coder Agent...")
    coder_app, coder_tools, coder_nome = AgentFactory.criar_agente("coder")
    print(f"   ✅ {coder_nome} criado com {len(coder_tools)} ferramentas")
    
    # Testar Researcher Agent
    testar_agente(
        researcher_app,
        researcher_nome,
        researcher_tools,
        "Busque artigos sobre machine learning e resuma os principais tópicos"
    )
    
    # Testar Coder Agent
    testar_agente(
        coder_app,
        coder_nome,
        coder_tools,
        "Gere um código Python para calcular a sequência de Fibonacci e depois revise-o"
    )
    
    print("\n" + "=" * 60)
    print("PRÓXIMO PASSO: 05_orquestracao_completa.py")
    print("=" * 60)
    print("Aprenda a orquestrar múltiplos agentes com um Supervisor!")
    print()
