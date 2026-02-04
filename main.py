"""
===========================================
MENU PRINCIPAL - TUTORIAL LANGGRAPH
===========================================

Menu interativo para executar os tutoriais de LangGraph.
Digite o número do tutorial que deseja executar.

Autor: Tutorial Didático LangGraph
"""

import os
import sys
import subprocess


# Tutoriais disponíveis
TUTORIAIS = {
    "00": {
        "arquivo": "00_pydantic_vantagens.py",
        "titulo": "Por que usar Pydantic?",
        "descricao": "Comparação TypedDict vs Pydantic e vantagens"
    },
    "01": {
        "arquivo": "01_fundamentos_grafo.py",
        "titulo": "Fundamentos do LangGraph",
        "descricao": "Conceitos básicos: StateGraph, nós, arestas"
    },
    "02": {
        "arquivo": "02_agente_com_ferramentas.py",
        "titulo": "Agente com Ferramentas",
        "descricao": "Tools, ToolNode, roteamento condicional"
    },
    "03": {
        "arquivo": "03_gerenciamento_estado.py",
        "titulo": "Gerenciamento de Estado",
        "descricao": "Pydantic, reducers, checkpointing"
    },
    "04": {
        "arquivo": "04_multiplos_agentes.py",
        "titulo": "Múltiplos Agentes",
        "descricao": "Researcher e Coder com Factory Pattern"
    },
    "05": {
        "arquivo": "05_orquestracao_completa.py",
        "titulo": "Orquestração Completa",
        "descricao": "3 padrões: Sequencial, Paralelo, Hierárquico"
    }
}


def limpar_tela():
    """Limpa a tela do terminal."""
    os.system('cls' if os.name == 'nt' else 'clear')


def exibir_menu():
    """Exibe o menu principal com os tutoriais disponíveis."""
    limpar_tela()
    print("=" * 70)
    print(" " * 15 + "TUTORIAL LANGGRAPH - MENU PRINCIPAL")
    print("=" * 70)
    print()
    
    for numero, info in TUTORIAIS.items():
        print(f"  [{numero}] {info['titulo']}")
        print(f"       └─ {info['descricao']}")
        print()
    
    print("  [99] Executar TODOS em sequência")
    print("   [0] Sair")
    print()
    print("=" * 70)


def executar_tutorial(numero: str):
    """Executa o tutorial selecionado."""
    if numero not in TUTORIAIS:
        print(f"\n❌ Tutorial '{numero}' não encontrado!")
        return False
    
    info = TUTORIAIS[numero]
    arquivo = info["arquivo"]
    
    # Verificar se o arquivo existe
    if not os.path.exists(arquivo):
        print(f"\n❌ Arquivo '{arquivo}' não encontrado!")
        return False
    
    print(f"\n🚀 Executando: {info['titulo']}")
    print("=" * 70)
    print()
    
    try:
        # Executar o arquivo Python
        resultado = subprocess.run(
            [sys.executable, arquivo],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            check=True
        )
        
        print()
        print("=" * 70)
        print(f"✅ Tutorial '{info['titulo']}' concluído com sucesso!")
        print("=" * 70)
        return True
        
    except subprocess.CalledProcessError as e:
        print()
        print("=" * 70)
        print(f"❌ Erro ao executar o tutorial: {e}")
        print("=" * 70)
        return False
    except KeyboardInterrupt:
        print()
        print("=" * 70)
        print("⚠️  Execução interrompida pelo usuário")
        print("=" * 70)
        return False


def executar_todos():
    """Executa todos os tutoriais em sequência."""
    print("\n🚀 Executando TODOS os tutoriais em sequência...")
    print("=" * 70)
    
    for numero in sorted(TUTORIAIS.keys()):
        info = TUTORIAIS[numero]
        print(f"\n\n📚 Iniciando: [{numero}] {info['titulo']}")
        print("-" * 70)
        
        if not executar_tutorial(numero):
            resposta = input("\n⚠️  Deseja continuar com os próximos? (s/n): ").lower()
            if resposta != 's':
                break
        
        if numero != max(TUTORIAIS.keys()):
            input("\n⏸️  Pressione ENTER para continuar com o próximo tutorial...")
    
    print("\n\n" + "=" * 70)
    print("🎉 Todos os tutoriais foram executados!")
    print("=" * 70)


def main():
    """Função principal do menu."""
    while True:
        exibir_menu()
        
        try:
            escolha = input("Digite sua escolha: ").strip()
            
            if escolha == "0":
                print("\n👋 Até logo! Obrigado por usar o tutorial LangGraph.")
                break
            
            elif escolha == "99":
                executar_todos()
                input("\n\n⏸️  Pressione ENTER para voltar ao menu...")
            
            elif escolha in TUTORIAIS:
                executar_tutorial(escolha)
                input("\n\n⏸️  Pressione ENTER para voltar ao menu...")
            
            else:
                print(f"\n❌ Opção inválida: '{escolha}'")
                input("⏸️  Pressione ENTER para continuar...")
        
        except KeyboardInterrupt:
            print("\n\n👋 Até logo!")
            break
        except Exception as e:
            print(f"\n❌ Erro inesperado: {e}")
            input("⏸️  Pressione ENTER para continuar...")


if __name__ == "__main__":
    main()