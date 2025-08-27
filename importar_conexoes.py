import streamlit as st
import requests
import psycopg2
from datetime import datetime

# CONFIGURAÇÕES DO BANCO POSTGRES
host = '189.113.15.139'
port = 5432
database = 'cerb_dados'
user = 'postgres'
password = 'postgres'

api_url = 'http://webapiidcel.azurewebsites.net/api/WebSvcExterno/ConsultaTotal'

def conectar_banco():
    return psycopg2.connect(
        host=host,
        port=port,
        dbname=database,
        user=user,
        password=password
    )

def parse_datetime(value):
    if value:
        try:
            return datetime.fromisoformat(value.replace('Z', '+00:00'))
        except Exception:
            return None
    return None

def inserir_dados(conn, dados, progress):
    cursor = conn.cursor()
    total_items = len(dados)
    for index, item in enumerate(dados):
        cursor.execute("""
            INSERT INTO public.conexoes_idcel (
                conexao_id, nome_grupo, nome_usuario_origem, usuario_partida, nome_usuario_destino,
                data_hora_criacao, data_hora_inicio, data_hora_em_atividade, data_hora_fim, status_conexao_id,
                tipo_conexao_id, celular, endereco, campo_livre_short, campo_livre,
                distancia_percorrida, distancia_prevista_km, email, tipo_destino_id, nome_empresa,
                status_con_id, indexador1, indexador2, prioridade, numero_pin,
                tipo_usu_cadastro, cad_uausuario_id, alt_uausuario_id, data_hora_chegada, distancia_prevista,
                link_mapa, comentario1, comentario2, comentario3, sucessor,
                foto1, foto2, foto3, foto4, foto5,
                data_hora_ult_atualizacao
            ) VALUES (
                %s,%s,%s,%s,%s,
                %s,%s,%s,%s,%s,
                %s,%s,%s,%s,%s,
                %s,%s,%s,%s,%s,
                %s,%s,%s,%s,%s,
                %s,%s,%s,%s,%s,
                %s,%s,%s,%s,%s,
                %s,%s,%s,%s,%s,
                %s
            )
            ON CONFLICT (conexao_id) DO NOTHING
        """, (
            item.get('ConexaoID'),
            item.get('NomeGrupo'),
            item.get('NomeUsuarioOrigem'),
            item.get('UsuarioPartida'),
            item.get('NomeUsuarioDestino'),
            parse_datetime(item.get('DataHoraCriacao')),
            parse_datetime(item.get('DataHoraInicio')),
            parse_datetime(item.get('DataHoraEmAtividade')),
            parse_datetime(item.get('DataHoraFim')),
            item.get('StatusConexaoID'),
            item.get('TipoConexaoID'),
            item.get('Celular'),
            item.get('Endereco'),
            item.get('CampoLivreShort'),
            item.get('CampoLivre'),
            item.get('DistanciaPercorrida'),
            item.get('DistanciaPrevistaKM'),
            item.get('Email'),
            item.get('TipoDestinoID'),
            item.get('NomeEmpresa'),
            item.get('StatusConID'),
            item.get('Indexador1'),
            item.get('Indexador2'),
            item.get('Prioridade'),
            item.get('NumeroPin'),
            item.get('TipoUsuCadastro'),
            item.get('Cad_UausuarioID'),
            item.get('Alt_UausuarioID'),
            parse_datetime(item.get('DataHoraChegada')),
            item.get('DistanciaPrevista'),
            item.get('LinkMapa'),
            item.get('Comentario1'),
            item.get('Comentario2'),
            item.get('Comentario3'),
            item.get('Sucessor'),
            item.get('Foto1'),
            item.get('Foto2'),
            item.get('Foto3'),
            item.get('Foto4'),
            item.get('Foto5'),
            parse_datetime(item.get('DataHoraUltAtualizacao'))
        ))
        progress.progress((index + 1) / total_items)
    conn.commit()
    cursor.close()

def pegar_dados_api(api_user, api_password, payload):
    auth = (api_user, api_password)
    response = requests.post(api_url, json=payload, auth=auth)
    response.raise_for_status()
    return response.json()

def processar_base(conn, api_user, api_password, payload, progress):
    st.write(f"Buscando dados para empresa {payload.get('Empresa')}...")
    dados = pegar_dados_api(api_user, api_password, payload)
    st.write(f"{len(dados)} registros obtidos para {payload.get('Empresa')}.")
    st.write(f"Inserindo dados no banco para {payload.get('Empresa')}...")
    inserir_dados(conn, dados, progress)
    st.success(f"Dados da empresa {payload.get('Empresa')} inseridos com sucesso.")

def main():
    st.title("Processamento de Dados")
    
    conn = None
    try:
        conn = conectar_banco()

        # Configurações para empresas
        empresas = [
            {
                "nome": "Cerbit Tecnologia",
                "usuario": 'gustavo.ribeiro_id@cerbconsulting.com.br',
                "senha": 'Gug@card1999',
                "payload": {
                    "Empresa": "Cerbit Tecnologia",
                    "DataInicioPeriodo": "2025-02-01",
                    "DataFimPeriodo": "2025-12-31",
                }
            },
            {
                "nome": "Santander Brasil",
                "usuario": 'gustavo.ribeiro_id2@cerbconsulting.com.br',
                "senha": '123mudar',
                "payload": {
                    "Empresa": "Santander Brasil",
                    "DataInicioPeriodo": "2025-02-01",
                    "DataFimPeriodo": "2025-12-31",
                }
            }
        ]

        for empresa in empresas:
            with st.spinner(f"Processando {empresa['nome']}..."):
                progress = st.progress(0)
                processar_base(conn, empresa['usuario'], empresa['senha'], empresa['payload'], progress)

    except Exception as e:
        st.error(f"Erro: {e}")
    finally:
        if conn:
            conn.close()

if __name__ == '__main__':
    main()
