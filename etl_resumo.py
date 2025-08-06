import pandas as pd
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os
from datetime import datetime
from dateutil.relativedelta import relativedelta

# 1. Carregar variáveis do .env
load_dotenv()

# 2. Conectar ao banco PostgreSQL
def conectar_banco():
    db_url = f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
    engine = create_engine(db_url)
    return engine

# 3. Extrair dados do último mês
def extrair_pedidos(engine):
    data_inicio = (datetime.today().replace(day=1) - relativedelta(months=1)).strftime('%Y-%m-%d')
    data_fim = datetime.today().replace(day=1).strftime('%Y-%m-%d')

    query = f"""
        SELECT id_pedido, data_pedido, cliente_id, produto_id, quantidade, valor_unitario
        FROM pedidos
        WHERE data_pedido >= '{data_inicio}' AND data_pedido < '{data_fim}'
    """
    df = pd.read_sql(query, engine)
    return df

# 4. Transformar: calcular faturamento por produto
def transformar_dados(df):
    df['faturamento'] = df['quantidade'] * df['valor_unitario']
    resumo = df.groupby('produto_id')['faturamento'].sum().reset_index()
    resumo['data_geracao'] = datetime.today().strftime('%Y-%m-%d')
    return resumo

# 5. Carregar no banco (nova tabela ou append)
def carregar_resumo(engine, resumo):
    resumo.to_sql('resumo_faturamento_produto', con=engine, if_exists='append', index=False)
    print("✅ Dados carregados com sucesso.")

# 6. Executar ETL
def executar_etl():
    print("🚀 Iniciando ETL...")
    engine = conectar_banco()
    df_pedidos = extrair_pedidos(engine)
    
    if df_pedidos.empty:
        print("⚠️ Nenhum pedido encontrado no período.")
        return

    resumo = transformar_dados(df_pedidos)
    carregar_resumo(engine, resumo)
    print("✅ ETL concluído com sucesso!")

if __name__ == "__main__":
    executar_etl()
