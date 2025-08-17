import os
import logging
import pandas as pd
from core.file_scanner import scan_directory
from core.dispatcher import dispatch_parser
from core.utils import setup_logging, create_output_dirs
from config import BANK_CODES

def main():
    # 设置日志
    setup_logging()
    logger = logging.getLogger(__name__)
    logger.info("程序启动")

    # 创建输出目录
    create_output_dirs()

    # 用户输入根目录
    root_dir = 'E:\测试银行数据' #input("请输入根目录路径: ").strip()
    if not os.path.isdir(root_dir):
        logger.error("无效的根目录路径")
        return

    # 遍历一级子目录（银行目录）
    for bank_dir in os.listdir(root_dir):
        bank_path = os.path.join(root_dir, bank_dir)
        if os.path.isdir(bank_path):
            # 提取银行代码（e.g., 001），检查前3位是否数字
            bank_code = bank_dir[:3] if bank_dir[:3].isdigit() else None
            if bank_code in BANK_CODES:
                logger.info(f"处理银行: {bank_dir}")
                
                # 初始化该银行的数据集合
                bank_accounts = []
                bank_transactions = []
                
                # 递归扫描银行目录下的所有Excel文件
                excel_files = scan_directory(bank_path)
                for file_path in excel_files:
                    try:
                        # 分发到对应解析器
                        account_info, transaction_flow = dispatch_parser(bank_code, file_path)
                        
                        # 将结果添加到银行级别的集合中
                        bank_accounts.append(account_info)
                        bank_transactions.append(transaction_flow)
                        
                        # 保存单个文件的结果（可选）
                        base_name = os.path.basename(file_path).split('.')[0]
                        account_file = os.path.join('output/results', f"{base_name}_account.json")
                        transaction_file = os.path.join('output/results', f"{base_name}_transaction.json")
                        account_info.to_json(account_file, orient='records', force_ascii=False)
                        transaction_flow.to_json(transaction_file, orient='records', force_ascii=False)
                        
                        logger.info(f"文件处理完成: {file_path}")
                    except Exception as e:
                        logger.error(f"处理文件 {file_path} 时出错: {e}")
                
                # 合并并保存该银行的所有结果
                if bank_accounts and bank_transactions:
                    try:
                        # 合并所有DataFrame
                        merged_accounts = pd.concat(bank_accounts, ignore_index=True)
                        merged_transactions = pd.concat(bank_transactions, ignore_index=True)
                        
                        # 保存银行级别的合并结果
                        bank_output_dir = os.path.join('output', 'bank_results')
                        os.makedirs(bank_output_dir, exist_ok=True)
                        
                        merged_accounts.to_json(
                            os.path.join(bank_output_dir, f"{bank_code}_all_accounts.json"), 
                            orient='records', 
                            force_ascii=False
                        )
                        merged_transactions.to_json(
                            os.path.join(bank_output_dir, f"{bank_code}_all_transactions.json"), 
                            orient='records', 
                            force_ascii=False
                        )
                        logger.info(f"银行 {bank_code} 的所有数据已合并保存")
                    except Exception as e:
                        logger.error(f"合并保存银行 {bank_code} 的数据时出错: {e}")

    logger.info("程序结束")

if __name__ == "__main__":
    main()