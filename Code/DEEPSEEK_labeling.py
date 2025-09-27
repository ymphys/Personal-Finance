import pandas as pd
import requests
import os
from dotenv import load_dotenv
from tqdm import tqdm

load_dotenv('../.env')
DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY')

def deepseek_label(prompt, api_key):
    url = "https://api.deepseek.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "deepseek-chat",
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "temperature": 0
    }
    response = requests.post(url, headers=headers, json=data, timeout=30)
    response.raise_for_status()
    return response.json()['choices'][0]['message']['content'].strip()

def row_to_prompt(row):
    return (
        f"日期：{row['Date']}，时间：{row['Time']}，类别：{row['Category']}，收支：{row['in/out']}，"
        f"金额：{row['Amount']}，描述：{row['Product_Description']}，状态：{row['Status']}，备注：{row['Note']}，"
        f"对方：{row['Counterparty']}，对方账号：{row['Counterparty_Account']}，支付方式：{row['Payment_Method']}。\n"
        "请为这条流水分配一个详细类别（如：饮料、投资、交通等），只输出类别名称。"
    )

# 0. 读取数据
df = pd.read_csv('../Data/update/cleaned.csv')
df_labeled = pd.read_csv('../Data/update/cleaned_labeled.csv')

# 合并 Date 和 Time 以及 sub_category
df = df.merge(
    df_labeled[['Date', 'Time', 'sub_category']].rename(columns={'sub_category': 'sub_category_labeled'}),
    on=['Date', 'Time'],
    how='left'
)

if 'sub_category' not in df.columns:
    df['sub_category'] = ''

df['sub_category'] = df['sub_category_labeled'].combine_first(df['sub_category'])
df.drop(columns=['sub_category_labeled'], inplace=True)

mask = df['sub_category'] == ''
for i, idx in enumerate(tqdm(df[mask].index)):
    prompt = row_to_prompt(df.loc[idx])
    try:
        label = deepseek_label(prompt, DEEPSEEK_API_KEY)
        df.at[idx, 'sub_category'] = label
        if i % 100 == 0:
            df.to_csv('../Data/update/cleaned_labeled.csv', index=False)
    except Exception as e:
        print(f"Error at {idx}: {e}")

df.to_csv('../Data/update/cleaned_labeled.csv', index=False)