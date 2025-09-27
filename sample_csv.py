import csv
import random
from pathlib import Path

def sample_csv(input_path, output_path, max_rows=None):
    # 关键列名
    key_columns = ['Product_Description', 'Counterparty']
    
    # 存储已见过的关键列组合
    seen = set()
    sampled_rows = []
    
    with open(input_path, mode='r', encoding='utf-8') as infile:
        reader = csv.DictReader(infile)
        fieldnames = reader.fieldnames
        
        # 第一步：按关键列去重
        for row in reader:
            key = tuple(row[col] for col in key_columns)
            if key not in seen:
                seen.add(key)
                sampled_rows.append(row)
        
        # 第二步：如果指定了最大行数，进行随机抽样
        if max_rows and len(sampled_rows) > max_rows:
            sampled_rows = random.sample(sampled_rows, max_rows)
    
    # 写入输出文件
    with open(output_path, mode='w', encoding='utf-8', newline='') as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(sampled_rows)
    
    return len(sampled_rows)  # 返回实际抽样行数

if __name__ == "__main__":
    # 输入输出文件路径
    input_file = Path("./Data/update/202505272148.csv")
    output_file = Path("./Data/update/sample.csv")
    
    # 执行抽样，限制最大100行
    row_count = sample_csv(input_file, output_file, max_rows=100)
    print(f"抽样完成，结果已保存到 {output_file}，共{row_count}行")