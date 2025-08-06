# Bot de Planejamento de Visitas Comerciais com Upload Web


import pandas as pd
import streamlit as st
from datetime import datetime, timedelta

st.set_page_config(page_title="Planejador de Visitas Comerciais", layout="wide")
st.title("📅 Planejador de Visitas Comerciais")

# ============ Upload de Arquivos ============
cotacoes_file = st.file_uploader("📤 Envie a planilha de COTAÇÕES", type=[".xlsx"])
clientes_file = st.file_uploader("📤 Envie a planilha de CLIENTES", type=[".xlsx"])

agenda_default = {
    "2025-08-05": "CED_REC",
    "2025-08-06": "CED_REC",
    "2025-08-07": "CED_IND",
    "2025-08-11": "CED_REC",
    "2025-08-15": "CED_REC",
    "2025-08-26": "CED_REC",
    "2025-08-27": "CED_REC",
}

agenda = st.text_area("🗓️ Agenda (JSON)", value=str(agenda_default))

# ============ Processamento ============
if cotacoes_file and clientes_file:
    cotacoes = pd.read_excel(cotacoes_file)
    clientes = pd.read_excel(clientes_file)
    agenda_dict = eval(agenda)

    def normalize(nome):
        return str(nome).strip().lower().replace("ltada", "ltda").replace("ltda.", "ltda").replace(" ", "")

    cotacoes['cliente_norm'] = cotacoes['Cliente'].apply(normalize)
    clientes['cliente_norm'] = clientes['Cliente'].apply(normalize)

    merged = pd.merge(cotacoes, clientes, on='cliente_norm', how='left')
    roteiros = []

    for data_str, regiao in agenda_dict.items():
        data = datetime.strptime(data_str, '%Y-%m-%d').date()
        filtrado = merged[(merged['Status'] == 'ABERTO') &
                          (merged['Regional'].str.contains(regiao))]
        top6 = filtrado.sort_values(by='Ton', ascending=False).head(6)

        for i, row in top6.iterrows():
            hora_inicio = datetime.combine(data, datetime.min.time()) + timedelta(hours=8+i)
            hora_fim = hora_inicio + timedelta(hours=1)
            roteiros.append({
                'Data': data,
                'Cliente': row['Cliente'],
                'Cidade': row.get('Cidade', ''),
                'Volume_ton': row['Ton'],
                'Telefone': row.get('telefone', ''),
                'Email': row.get('email', ''),
                'Hora_Inicio': hora_inicio.strftime('%H:%M'),
                'Hora_Fim': hora_fim.strftime('%H:%M'),
                'Regiao': regiao
            })

    df_resultado = pd.DataFrame(roteiros)
    st.success(f"✅ {len(df_resultado)} visitas planejadas!")
    st.dataframe(df_resultado, use_container_width=True)

    # Exportar Excel
    def to_excel(df):
        from io import BytesIO
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='Roteiro')
        return output.getvalue()

    st.download_button(
        "📥 Baixar Roteiro em Excel",
        data=to_excel(df_resultado),
        file_name="roteiro_visitas.xlsx"
    )
else:
    st.info("🚨 Envie os dois arquivos para iniciar o planejamento.")
