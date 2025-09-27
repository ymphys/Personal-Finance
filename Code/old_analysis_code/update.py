import Analysis as ana
import multiprocessing as mp
from datetime import datetime, timedelta
from functools import partial

# update the current date and merge it with the previous one
ana.data_process.update_and_clean()

# take input from the user
print("Please enter the date you want to update to:")
Year = str(input("Year: "))
End_Month = str(input("Month: "))
End_Day = str(input("Day: "))

# update the overall data
ana.analysis_and_print('2021','04','1','2025', \
    End_Month,End_Day,'MS','Over_all')

# update the data after work
ana.analysis_and_print('2024','07','08','2025', \
    End_Month,End_Day,'MS','After_work')

# update the lastest year data
ana.analysis_and_print('2025','01','01','2025', \
    End_Month,End_Day,'MS','2025')

def generate_monthly_analysis(start_date, end_date, resam_f='D'):
    """
    自动执行逐月分析。
    
    :param start_date: 开始日期，格式为 'YYYY-MM-DD'
    :param end_date: 结束日期，格式为 'YYYY-MM-DD'
    :param resam_f: 重采样频率，默认为 'D'（每日）
    """
    current_date = datetime.strptime(start_date, '%Y-%m-%d')
    end_date = datetime.strptime(end_date, '%Y-%m-%d')

    while current_date <= end_date:
        # 获取当前月的开始和结束日期
        start_year = current_date.year
        start_month = current_date.month
        start_day = 1

        next_month = current_date + timedelta(days=32)
        next_month = next_month.replace(day=1)
        end_year = next_month.year
        end_month = next_month.month
        end_day = (next_month - timedelta(days=1)).day

        # 生成 Period_Name
        period_name = f"{start_year}{str(start_month).zfill(2)}"

        # 调用分析函数，确保日期格式正确
        ana.analysis_and_print(
            str(start_year), str(start_month).zfill(2), str(start_day),
            str(start_year), str(start_month).zfill(2), str(end_day),
            resam_f, period_name
        )

        # 更新当前日期到下个月
        current_date = next_month

# update the lastest month data
End_Date = '2025'+'-'+End_Month+'-'+End_Day
generate_monthly_analysis('2025-05-01', End_Date)