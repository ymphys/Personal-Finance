import pandas as pd
import matplotlib.pyplot as plt
import os
from pathlib import Path
import logging

# 设置matplotlib支持中文显示
plt.rcParams['font.sans-serif'] = ['Arial Unicode MS', 'SimHei', 'Microsoft YaHei', 'PingFang SC', 'STHeiti']  # 优先使用这些字体
plt.rcParams['axes.unicode_minus'] = False  # 解决负号显示问题

logging.basicConfig(level=logging.INFO)

# 将工作目录设置为脚本所在目录
os.chdir(os.path.dirname(os.path.abspath(__file__)))

DATA_DIR = Path("../Data")
MERGE_FILE = DATA_DIR / "merge.csv"
CURRENT_FILE = DATA_DIR / "update" / "current.csv"

class data_process:
    def update_and_clean():
        try:
            logging.info("Updating the current month data...")
            cur_month = pd.read_csv(CURRENT_FILE)
            merge = pd.read_csv(MERGE_FILE)
            # 合并、清洗和导出逻辑...
            logging.info("Merging the current month data...")
            merge = pd.concat([merge, cur_month])
            merge['Category'] = merge['Category'].str.strip()
            merge = merge.drop_duplicates()
            merge['Date'] = pd.to_datetime(merge['Date'])  # Convert 'Date' column to datetime
            merge = merge.set_index('Date').sort_index()  # Set 'Date' as index and sort index
            merge.to_csv('../Data/merge.csv')
            logging.info("Merge completed!")
        except FileNotFoundError as e:
            logging.error(f"File not found: {e}")
    
    def read_in_df_period(Start_Year,Start_Month,Start_Day,End_Year,End_Month,End_Day):
        merge = pd.read_csv('../Data/merge.csv',index_col=0, parse_dates=True)
        merge.sort_index(ascending=True,inplace=True)
        merge_period=merge.loc[f'{Start_Year}-{Start_Month}-{Start_Day}':f'{End_Year}-{End_Month}-{End_Day}']
        pd.set_option('display.max_rows', None)
        return merge_period
    
    def print_analysis(merge,file,Period_Name):
        # 文件开头
        print(f'# {Period_Name}期间收支情况分析\n', file=file)

        # 筛选收入和支出
        out = merge[merge['Amount'] > 0]
        income = merge[merge['Amount'] < 0]
        
        # 将收入金额改为正值
        income.loc[:, 'Amount'] = -income['Amount']

        # 计算总收入和总支出，并保留两位小数
        total_income = round(income['Amount'].sum(), 2)
        total_expenditure = round(out['Amount'].sum(), 2)
        # 计算投资收入和投资支出，并保留两位小数
        investments_income = income[income['Category'] == 'investment']
        investments_expenses = out[out['Category'] == 'investment']
        total_investment_expense=round(investments_expenses['Amount'].sum(), 2)
        total_investment_income=round(investments_income['Amount'].sum(), 2)
        # 计算出差支出和报销收入，并保留两位小数
        business_trip_expenses = out[out['Details'].str.contains('报销', na=False)]
        total_business_trip_expenses = round(business_trip_expenses['Amount'].sum(), 2)
        business_trip_reimbursement = income[income['Details'].str.contains('报销', na=False)]
        total_business_trip_reimbursement = round(business_trip_reimbursement['Amount'].sum(), 2)
        # 计算转账支出
        transfer_expenses = out[out['Category'] == 'Transfer']
        total_transfer_expenses = round(transfer_expenses['Amount'].sum(), 2)
        # 计算旅行指出
        trip_expenses = out[(out['Category'] == 'Travel') & (~out['Details'].str.contains('报销', na=False))]
        total_trip_expenses = round(trip_expenses['Amount'].sum(), 2)
        

        # 打印收入和支出分析
        print('## 收支数据', file=file)
        print('### 总收入，总支出和净收入/支出', file=file)
        def print_summary(label, value):
            print(f"- 本时间段{label}为 **{value:.2f} 元**\n", file=file)
        
        print_summary("总收入", total_income)
        print_summary("总投资收入", total_investment_income)
        print_summary("总出差报销收入", total_business_trip_reimbursement)
        print_summary("总支出", total_expenditure)
        print_summary("总投资支出", total_investment_expense)
        print_summary("总出差支出", total_business_trip_expenses)
        # print_summary("总旅行支出", total_trip_expenses)
        print_summary("总转账支出", total_transfer_expenses)
        print_summary("其他支出", total_expenditure-total_investment_expense-total_business_trip_expenses-total_transfer_expenses)
        # 打印净收入或净支出
        net_amount = total_income - total_expenditure
        if net_amount > 0:
            print_summary("净收入", net_amount)
        else:
            print_summary("净支出", -net_amount)
        

        # 打印收入细目（代码块格式）
        print('------------------------------', file=file)
        print(f"### 本时间段收入共计{total_income}元，按照降序排列如下：\n", file=file)
        print('```', file=file)  # 开始代码块
        print(income.sort_values(by='Amount', ascending=False).to_string(), file=file)
        print('```\n', file=file)  # 结束代码块

        # 打印投资支出
        print(f"### 本时间段投资支出共计{total_investment_expense}元，按照降序排列如下：\n", file=file)
        print('```', file=file)  # 开始代码块
        print(investments_expenses.sort_values(by='Amount', ascending=False).to_string(), file=file)
        print('```\n', file=file)  # 结束代码块
        
        # 打印转账支出
        print(f"### 本时间段转账支出共计{total_transfer_expenses}元，按照降序排列如下：\n", file=file)
        print('```', file=file)  # 开始代码块
        print(transfer_expenses.sort_values(by='Amount', ascending=False).to_string(), file=file)
        print('```\n', file=file)  # 结束代码块

        # 打印出差支出
        print(f"### 本时间段出差支出共计{total_business_trip_expenses}元，按照降序排列如下：\n", file=file)
        print('```', file=file)  # 开始代码块
        print(business_trip_expenses.sort_values(by='Amount', ascending=False).to_string(), file=file)
        print('```\n', file=file)  # 结束代码块

        # 打印旅行支出
        print(f"### 本时间段旅行支出共计{total_trip_expenses}元，按照降序排列如下：\n", file=file)
        print('```', file=file)  # 开始代码块
        print(trip_expenses.sort_values(by='Amount', ascending=False).to_string(), file=file)
        print('```\n', file=file)  # 结束代码块

        # 打印数码支出
        digital_expenses = out[out['Category'] == 'Digital']
        total_digital_expenses = round(digital_expenses['Amount'].sum(), 2)
        print(f"### 本时间段数码支出共计{total_digital_expenses}元，按照降序排列如下：\n", file=file)
        print('```', file=file)  # 开始代码块
        print(digital_expenses.sort_values(by='Amount', ascending=False).to_string(), file=file)
        print('```\n', file=file)  # 结束代码块

        # 打印礼物支出
        gift_expenses = out[out['Category'] == 'Gifts']
        total_gift_expenses = round(gift_expenses['Amount'].sum(), 2)
        print(f"### 本时间段礼物支出共计{total_gift_expenses}元，按照降序排列如下：\n", file=file)
        print('```', file=file)  # 开始代码块
        print(gift_expenses.sort_values(by='Amount', ascending=False).to_string(), file=file)
        print('```\n', file=file)  # 结束代码块

        # 打印食物支出
        food_expenses = out[out['Category'] == 'Food']
        total_food_expenses = round(food_expenses['Amount'].sum(), 2)
        print(f"### 本时间段食物支出共计{total_food_expenses}元，按照降序排列如下：\n", file=file)
        print('```', file=file)  # 开始代码块
        print(food_expenses.sort_values(by='Amount', ascending=False).to_string(), file=file)
        print('```\n', file=file)  # 结束代码块

        # 打印饮料支出
        drink_expenses = out[out['Category'] == 'Drink']
        total_drink_expenses = round(drink_expenses['Amount'].sum(), 2)
        print(f"### 本时间段饮料支出共计{total_drink_expenses}元，按照降序排列如下：\n", file=file)
        print('```', file=file)  # 开始代码块
        print(drink_expenses.sort_values(by='Amount', ascending=False).to_string(), file=file)
        print('```\n', file=file)  # 结束代码块

        # 打印大于 200 元的其他支出细目（代码块格式）
        print('------------------------------', file=file)
        excluded_categories = ['Food', 'Drink', 'investment', 'Transfer', 'Digital', 'Gifts', 'Travel']
        other_expenses = out[
            (out['Amount'] > 200) &
            (~out['Category'].isin(excluded_categories))
        ]
        total_other_expenses = round(other_expenses['Amount'].sum(), 2)
        print(f"### 本时间段大于 200 元的其他支出共计{total_other_expenses}元，按照降序排列如下：\n", file=file)
        print('```', file=file)  # 开始代码块
        print(other_expenses.sort_values(by='Amount', ascending=False).to_string(), file=file)
        print('```\n', file=file)  # 结束代码块

        # 按类别汇总支出
        print('------------------------------', file=file)
        print("### 本时间段支出按类别汇总如下：\n", file=file)
        print('```', file=file)  # 开始代码块
        print(out.drop(columns='Details').groupby('Category').sum() \
            .sort_values(by='Amount', ascending=False), file=file)
        print('```\n', file=file)  # 结束代码块

        # 按类别汇总收入
        print('------------------------------', file=file)
        print("### 本时间段收入按类别汇总如下：\n", file=file)
        print('```', file=file)  # 开始代码块
        print(income.drop(columns='Details').groupby('Category').sum() \
            .sort_values(by='Amount', ascending=False), file=file)    
        print('```\n', file=file)  # 结束代码块

class chart_generation:
    def dfpie(df, title_label, folder_name):
        grouped_df = df.groupby('Category')['Amount'].sum().sort_values()
        if title_label == 'income':
            grouped_df = -grouped_df

        categories = grouped_df.index.tolist()
        amounts = grouped_df.tolist()
        total = grouped_df.sum()
        percentages = (grouped_df / total * 100).tolist()

        plt.figure(figsize=(6, 6))
        custom_labels, custom_autopct = chart_generation.custom_labels_autopct(categories, percentages)
        plt.pie(amounts, labels=custom_labels, autopct=custom_autopct, startangle=90, labeldistance=1.1, textprops={'fontsize': 10})
        
        chart_generation.set_plot_properties(f'{title_label} by Category')
        chart_generation.save_plot(plt, folder_name, f'{title_label}_pie')

    def out_vs_time(df, category, folder_name, resam_f):
        resam_df = df.query(f"Amount > 0 and Category == '{category}'").drop(columns=['Category', 'Details']).resample(resam_f).sum()
        resam_mean = resam_df['Amount'].mean()
        title_text = 'Daily' if resam_f == 'D' else 'Monthly'

        plt.figure(figsize=(12, 6))
        plt.plot(resam_df.index, resam_df['Amount'], marker='o', linestyle='-', label='Total Amount')
        plt.axhline(y=resam_mean, color='r', linestyle='--', label='Mean')
        chart_generation.set_plot_properties(f'{title_text} {category} expenditures', xlabel=resam_f, ylabel='Amount', rotation=45)
        
        plt.legend()
        plt.text(resam_df.index[-1], resam_mean, f'Mean: {resam_mean:.2f}', ha='right', va='bottom')
        chart_generation.save_plot(plt, folder_name, f'{resam_f}_{category}_expenditures')

    def investment_analysis(merge_period, folder_name, investment_types):
        """
        分析投资数据，按投资类型分类并生成图表
        
        参数:
        merge_period: 包含投资数据的DataFrame
        folder_name: 保存图表的文件夹路径
        investment_types: 投资类型列表，如['纳指', '标普', '黄金']
        """
        # 筛选投资类数据
        invsmt = merge_period[merge_period['Category'] == 'investment']
        
        # 创建投资分析结果文件
        with open(f"{folder_name}/investment_analysis.md", 'w') as f:
            f.write('# 投资分析\n\n')
            
            for inv_type in investment_types:
                # 筛选特定投资类型的数据
                inv_data = invsmt[invsmt['Details'].str.contains(inv_type, na=False)]
                
                if len(inv_data) == 0:
                    continue
                
                # 计算该投资类型的总金额
                total_amount = inv_data['Amount'].sum()
                
                # 判断盈亏情况
                if total_amount > 0:
                    result = f"该项投资这段时间亏损{total_amount:.2f}元"
                else:
                    result = f"该项投资这段时间盈利{-total_amount:.2f}元"
                
                # 写入分析结果
                f.write(f"## {inv_type}投资分析\n\n")
                f.write(f"{result}\n\n")
                
                # 分离收入和支出
                income = inv_data[inv_data['Amount'] < 0].copy()
                expense = inv_data[inv_data['Amount'] > 0].copy()
                
                # 将收入金额转为正值以便于分析
                income.loc[:, 'Amount'] = -income['Amount']
                
                # 按日期汇总收入和支出
                income_daily = income.groupby(income.index)['Amount'].sum()
                expense_daily = expense.groupby(expense.index)['Amount'].sum()
                
                # 绘制收入折线图
                if not income_daily.empty:
                    plt.figure(figsize=(12, 6))
                    plt.plot(income_daily.index, income_daily.values, marker='o', linestyle='-', color='green', label='收入')
                    plt.axhline(y=income_daily.mean(), color='r', linestyle='--', label='平均收入')
                    chart_generation.set_plot_properties(f'{inv_type}投资收入', xlabel='日期', ylabel='金额', rotation=45)
                    plt.legend()
                    plt.text(income_daily.index[-1], income_daily.mean(), f'平均: {income_daily.mean():.2f}', ha='right', va='bottom')
                    chart_generation.save_plot(plt, folder_name, f'{inv_type}_income')
                    f.write(f"### {inv_type}投资收入趋势\n\n")
                    f.write(f"![{inv_type}投资收入趋势](./{inv_type}_income.png)\n\n")
                
                # 绘制支出折线图
                if not expense_daily.empty:
                    plt.figure(figsize=(12, 6))
                    plt.plot(expense_daily.index, expense_daily.values, marker='o', linestyle='-', color='red', label='支出')
                    plt.axhline(y=expense_daily.mean(), color='r', linestyle='--', label='平均支出')
                    chart_generation.set_plot_properties(f'{inv_type}投资支出', xlabel='日期', ylabel='金额', rotation=45)
                    plt.legend()
                    plt.text(expense_daily.index[-1], expense_daily.mean(), f'平均: {expense_daily.mean():.2f}', ha='right', va='bottom')
                    chart_generation.save_plot(plt, folder_name, f'{inv_type}_expense')
                    f.write(f"### {inv_type}投资支出趋势\n\n")
                    f.write(f"![{inv_type}投资支出趋势](./{inv_type}_expense.png)\n\n")
                
                # 打印详细数据
                f.write(f"### {inv_type}投资详细数据\n\n")
                f.write("```\n")
                f.write(inv_data.sort_values(by='Amount', ascending=False).to_string())
                f.write("\n```\n\n")
                
                f.write("---\n\n")
        
        return f"{folder_name}/investment_analysis.md"

    def save_plot(plt, folder_name, filename):
        """
        辅助函数，用于保存图形文件。
        """
        plt.savefig(f"{folder_name}/{filename}.png")
        plt.close()

    def custom_labels_autopct(categories, percentages, threshold=3):
        """
        根据百分比生成自定义标签和自动百分比显示格式。
        只显示大于给定阈值的百分比和标签。
        """
        def custom_autopct(pct):
            return ('%1.1f%%' % pct) if pct > threshold else ''
        
        custom_labels = [category if pct > threshold else '' for category, pct in zip(categories, percentages)]
        
        return custom_labels, custom_autopct

    def set_plot_properties(title, xlabel=None, ylabel=None, rotation=0):
        """
        设置图表的通用属性。
        """
        plt.title(title)
        if xlabel:
            plt.xlabel(xlabel)
        if ylabel:
            plt.ylabel(ylabel)
        plt.xticks(rotation=rotation)

def analysis_and_print(Start_Year,Start_Month,Start_Day,End_Year,End_Month,End_Day,resam_f,Period_Name):
    folder_name = f'../Note/{Period_Name}'
    os.makedirs(folder_name, exist_ok=True)  # exist_ok=True 表示如果文件夹已存在，不会报错
    merge_period = data_process.read_in_df_period(Start_Year,Start_Month,Start_Day,End_Year,End_Month,End_Day)
    chart_generation.dfpie(merge_period[merge_period['Amount'] > 0],'expenditure',folder_name)
    chart_generation.dfpie(merge_period[merge_period['Amount'] < 0],'income',folder_name)
    [chart_generation.out_vs_time(merge_period, category, folder_name, resam_f) for category in ['Food','Drink','Groceries']]
    
    # 添加投资分析
    investment_types = ['纳指', '标普', '黄金', '美元']
    investment_analysis_file = chart_generation.investment_analysis(merge_period, folder_name, investment_types)
    
    print(f"Writing the results into {folder_name}+/{Period_Name}-analysis.md")
    with open(folder_name+f'/{Period_Name}-analysis.md', 'w') as f:
        data_process.print_analysis(merge_period, f, Period_Name)
        f.write('### 按收支类别绘制饼状图\n\n')
        f.write(f'\n![各类收入饼图](./income_pie.png)\n')
        f.write(f'\n![各类支出饼图](./expenditure_pie.png)\n')
        f.write('### 日常支出折线图\n\n')
        [f.write(f'\n![日常支出折线图](./{resam_f}_{category}_expenditures.png)\n') for category in ['Food','Drink','Groceries']]
        
        # 添加投资分析链接
        f.write('### 投资分析\n\n')
        f.write(f'详细投资分析请查看 [投资分析报告](./investment_analysis.md)\n')
        
    print("Writing succeed! You may open the file now!")
    # print("Writing succeed! Openning the file now...")
    # file_path = folder_name+f'/{Period_Name}-analysis.md'
    # os.system(f'open -a Typora "{file_path}"')




