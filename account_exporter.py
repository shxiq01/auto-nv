import json
import csv
import pandas as pd
from datetime import datetime
from typing import List, Dict, Optional
import os

class AccountExporter:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        self.ensure_output_dir()
    
    def ensure_output_dir(self):
        """确保输出目录存在"""
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
    
    def generate_timestamp(self) -> str:
        """生成时间戳用于文件名"""
        return datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def export_to_json(self, successful_accounts: List[Dict], failed_accounts: List[Dict] = None, filename: Optional[str] = None) -> str:
        """导出账号信息到JSON文件"""
        if filename is None:
            filename = f"accounts_{self.generate_timestamp()}.json"
        
        filepath = os.path.join(self.output_dir, filename)
        
        export_data = {
            "export_time": datetime.now().isoformat(),
            "summary": {
                "total_successful": len(successful_accounts),
                "total_failed": len(failed_accounts) if failed_accounts else 0,
                "success_rate": f"{len(successful_accounts)/(len(successful_accounts) + len(failed_accounts or []))*100:.2f}%"
            },
            "successful_accounts": successful_accounts,
            "failed_accounts": failed_accounts or []
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def export_to_csv(self, successful_accounts: List[Dict], filename: Optional[str] = None) -> str:
        """导出成功账号到CSV文件"""
        if filename is None:
            filename = f"successful_accounts_{self.generate_timestamp()}.csv"
        
        filepath = os.path.join(self.output_dir, filename)
        
        if not successful_accounts:
            # 创建空文件并添加表头
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['username', 'email', 'password', 'confirmPassword', 'registration_time'])
            return filepath
        
        # 添加注册时间字段
        for account in successful_accounts:
            if 'registration_time' not in account:
                account['registration_time'] = datetime.now().isoformat()
        
        # 获取所有可能的字段名
        fieldnames = set()
        for account in successful_accounts:
            fieldnames.update(account.keys())
        
        # 确保关键字段在前面
        ordered_fieldnames = ['username', 'email', 'password', 'confirmPassword']
        remaining_fields = sorted(fieldnames - set(ordered_fieldnames))
        fieldnames = ordered_fieldnames + remaining_fields
        
        with open(filepath, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(successful_accounts)
        
        return filepath
    
    def export_to_excel(self, successful_accounts: List[Dict], failed_accounts: List[Dict] = None, filename: Optional[str] = None) -> str:
        """导出账号信息到Excel文件"""
        if filename is None:
            filename = f"accounts_{self.generate_timestamp()}.xlsx"
        
        filepath = os.path.join(self.output_dir, filename)
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # 成功账号工作表
            if successful_accounts:
                df_success = pd.DataFrame(successful_accounts)
                df_success.to_excel(writer, sheet_name='成功账号', index=False)
            else:
                # 创建空的成功账号表
                df_success = pd.DataFrame(columns=['username', 'email', 'password', 'confirmPassword'])
                df_success.to_excel(writer, sheet_name='成功账号', index=False)
            
            # 失败账号工作表
            if failed_accounts:
                df_failed = pd.DataFrame(failed_accounts)
                df_failed.to_excel(writer, sheet_name='失败账号', index=False)
            
            # 汇总信息工作表
            summary_data = {
                '指标': ['成功注册数量', '失败注册数量', '总注册尝试', '成功率', '导出时间'],
                '数值': [
                    len(successful_accounts),
                    len(failed_accounts) if failed_accounts else 0,
                    len(successful_accounts) + len(failed_accounts or []),
                    f"{len(successful_accounts)/(len(successful_accounts) + len(failed_accounts or []))*100:.2f}%" if (len(successful_accounts) + len(failed_accounts or [])) > 0 else "0%",
                    datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                ]
            }
            df_summary = pd.DataFrame(summary_data)
            df_summary.to_excel(writer, sheet_name='注册汇总', index=False)
        
        return filepath
    
    def export_credentials_only(self, successful_accounts: List[Dict], format: str = 'txt', filename: Optional[str] = None) -> str:
        """导出纯账号密码信息（用于快速测试）"""
        if filename is None:
            filename = f"credentials_{self.generate_timestamp()}.{format}"
        
        filepath = os.path.join(self.output_dir, filename)
        
        if format == 'txt':
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("# 批量注册账号凭据\n")
                f.write(f"# 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"# 总计: {len(successful_accounts)} 个账号\n\n")
                
                for i, account in enumerate(successful_accounts, 1):
                    f.write(f"{i:03d}. {account['username']} | {account['password']}\n")
        
        elif format == 'json':
            credentials = [
                {
                    'username': account['username'],
                    'password': account['password'],
                    'email': account['email']
                } 
                for account in successful_accounts
            ]
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump({
                    'export_time': datetime.now().isoformat(),
                    'count': len(credentials),
                    'credentials': credentials
                }, f, indent=2, ensure_ascii=False)
        
        return filepath
    
    def export_all_formats(self, successful_accounts: List[Dict], failed_accounts: List[Dict] = None) -> Dict[str, str]:
        """导出所有格式的文件"""
        timestamp = self.generate_timestamp()
        
        files_created = {}
        
        try:
            # JSON格式（包含完整信息）
            files_created['json'] = self.export_to_json(
                successful_accounts, failed_accounts, 
                f"complete_accounts_{timestamp}.json"
            )
            
            # CSV格式（成功账号）
            files_created['csv'] = self.export_to_csv(
                successful_accounts, 
                f"successful_accounts_{timestamp}.csv"
            )
            
            # Excel格式（包含汇总）
            files_created['excel'] = self.export_to_excel(
                successful_accounts, failed_accounts, 
                f"accounts_report_{timestamp}.xlsx"
            )
            
            # 纯文本凭据
            files_created['credentials_txt'] = self.export_credentials_only(
                successful_accounts, 'txt', 
                f"credentials_{timestamp}.txt"
            )
            
            # JSON凭据
            files_created['credentials_json'] = self.export_credentials_only(
                successful_accounts, 'json', 
                f"credentials_{timestamp}.json"
            )
            
        except Exception as e:
            print(f"导出文件时出错: {e}")
            raise
        
        return files_created
    
    def print_summary(self, successful_accounts: List[Dict], failed_accounts: List[Dict] = None):
        """打印注册结果摘要"""
        print("\n" + "="*60)
        print("批量注册结果汇总")
        print("="*60)
        print(f"成功注册: {len(successful_accounts)} 个账号")
        print(f"注册失败: {len(failed_accounts) if failed_accounts else 0} 个账号")
        
        total = len(successful_accounts) + len(failed_accounts or [])
        if total > 0:
            success_rate = len(successful_accounts) / total * 100
            print(f"成功率: {success_rate:.2f}%")
        
        if successful_accounts:
            print("\n前5个成功注册的账号:")
            for i, account in enumerate(successful_accounts[:5], 1):
                print(f"{i}. {account['username']} - {account['email']}")
        
        if failed_accounts:
            print(f"\n失败原因统计:")
            failure_reasons = {}
            for account in failed_accounts:
                reason = account.get('failure_reason', '未知原因')
                failure_reasons[reason] = failure_reasons.get(reason, 0) + 1
            
            for reason, count in failure_reasons.items():
                print(f"  {reason}: {count} 次")
        
        print("="*60)

# 测试和使用示例
if __name__ == "__main__":
    # 示例数据
    successful_accounts = [
        {'username': 'testuser1', 'email': 'test1@example.com', 'password': 'pass123', 'confirmPassword': 'pass123'},
        {'username': 'testuser2', 'email': 'test2@example.com', 'password': 'pass456', 'confirmPassword': 'pass456'}
    ]
    
    failed_accounts = [
        {'username': 'failuser1', 'email': 'fail1@example.com', 'password': 'failpass', 'failure_reason': '用户名已存在'}
    ]
    
    exporter = AccountExporter()
    
    # 导出所有格式
    files = exporter.export_all_formats(successful_accounts, failed_accounts)
    
    print("创建的文件:")
    for format_type, filepath in files.items():
        print(f"{format_type}: {filepath}")
    
    # 打印摘要
    exporter.print_summary(successful_accounts, failed_accounts)