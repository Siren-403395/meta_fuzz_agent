"""
补丁验证模块：验证生成的补丁是否有效
"""
from typing import Dict, Any, List, Optional
from pathlib import Path
import re
import subprocess

class PatchValidator:
    """补丁验证器：验证补丁的语法和逻辑正确性"""
    
    def __init__(self, work_dir: Path):
        """
        初始化验证器
        
        Args:
            work_dir: 工作目录路径
        """
        self.work_dir = work_dir
        self.work_dir.mkdir(parents=True, exist_ok=True)
    
    def validate_patch(self, patch_content: str, source_file: Path) -> Dict[str, Any]:
        """
        验证补丁
        
        Args:
            patch_content: 补丁内容（git diff格式）
            source_file: 源文件路径
            
        Returns:
            验证结果
        """
        results = {
            "syntax_valid": False,
            "format_valid": False,
            "errors": [],
            "warnings": []
        }
        
        # 1. 验证补丁格式
        format_check = self._check_patch_format(patch_content)
        results["format_valid"] = format_check["valid"]
        results["errors"].extend(format_check.get("errors", []))
        results["warnings"].extend(format_check.get("warnings", []))
        
        if not results["format_valid"]:
            return results
        
        # 2. 验证C语法（简化版）
        syntax_check = self._check_c_syntax(patch_content)
        results["syntax_valid"] = syntax_check["valid"]
        results["errors"].extend(syntax_check.get("errors", []))
        results["warnings"].extend(syntax_check.get("warnings", []))
        
        # 3. 检查常见的代码问题
        code_checks = self._check_code_quality(patch_content)
        results["warnings"].extend(code_checks.get("warnings", []))
        
        return results
    
    def _check_patch_format(self, patch_content: str) -> Dict[str, Any]:
        """检查补丁格式"""
        result = {
            "valid": False,
            "errors": [],
            "warnings": []
        }
        
        if not patch_content.strip():
            result["errors"].append("补丁内容为空")
            return result
        
        # 检查是否包含diff标记
        has_diff_header = (
            "---" in patch_content or 
            "+++" in patch_content or 
            "diff --git" in patch_content
        )
        
        if not has_diff_header:
            result["warnings"].append("补丁格式可能不标准（缺少diff标记）")
        
        # 检查是否有实际的代码修改
        has_additions = re.search(r'^\+\+', patch_content, re.MULTILINE)
        has_deletions = re.search(r'^--', patch_content, re.MULTILINE)
        
        if not has_additions and not has_deletions:
            result["errors"].append("补丁中没有实际的代码修改")
            return result
        
        # 基本格式检查通过
        result["valid"] = True
        return result
    
    def _check_c_syntax(self, patch_content: str) -> Dict[str, Any]:
        """检查C语法（简化版）"""
        result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        # 提取添加的代码行
        added_lines = []
        for line in patch_content.split('\n'):
            if line.startswith('+') and not line.startswith('+++'):
                code_line = line[1:].strip()
                if code_line and not code_line.startswith('//') and not code_line.startswith('/*'):
                    added_lines.append(code_line)
        
        added_code = '\n'.join(added_lines)
        
        # 基本语法检查
        # 检查括号匹配
        open_braces = added_code.count('{')
        close_braces = added_code.count('}')
        if open_braces != close_braces:
            result["warnings"].append(f"大括号可能不匹配（{open_braces} 开，{close_braces} 闭）")
        
        open_parens = added_code.count('(')
        close_parens = added_code.count(')')
        if open_parens != close_parens:
            result["warnings"].append(f"圆括号可能不匹配（{open_parens} 开，{close_parens} 闭）")
        
        # 检查常见错误模式
        if re.search(r';\s*;', added_code):  # 连续分号
            result["warnings"].append("可能存在连续分号")
        
        if re.search(r'=\s*=\s*=', added_code):  # 连续等号
            result["warnings"].append("可能存在连续等号（应该是==而不是===）")
        
        return result
    
    def _check_code_quality(self, patch_content: str) -> Dict[str, Any]:
        """检查代码质量"""
        result = {
            "warnings": []
        }
        
        # 检查是否有注释
        has_comments = '//' in patch_content or '/*' in patch_content
        if not has_comments and len(patch_content) > 200:
            result["warnings"].append("补丁代码较长但缺少注释，建议添加说明")
        
        # 检查是否有错误处理
        added_code = '\n'.join([
            line[1:].strip() for line in patch_content.split('\n')
            if line.startswith('+') and not line.startswith('+++')
        ])
        
        # 检查指针使用是否有空指针检查
        if '*' in added_code and 'NULL' not in added_code and 'null' not in added_code.lower():
            result["warnings"].append("使用了指针但未看到空指针检查，请确认安全性")
        
        return result
    
    def apply_patch_dry_run(self, patch_content: str, source_file: Path) -> Dict[str, Any]:
        """
        尝试应用补丁（ dry run，不实际修改文件）
        
        Args:
            patch_content: 补丁内容
            source_file: 源文件路径
            
        Returns:
            应用结果（模拟）
        """
        result = {
            "can_apply": False,
            "errors": [],
            "warnings": []
        }
        
        if not source_file.exists():
            result["errors"].append(f"源文件不存在: {source_file}")
            return result
        
        # 简单的dry run检查：验证补丁中提到的文件路径
        patch_files = self._extract_files_from_patch(patch_content)
        if patch_files:
            for file_path in patch_files:
                if not file_path.startswith('a/') and not file_path.startswith('b/'):
                    # 检查文件是否存在（相对于工作目录）
                    full_path = self.work_dir / file_path
                    if not full_path.exists():
                        result["warnings"].append(f"补丁中提到的文件不存在: {file_path}")
        
        # 如果格式验证通过，认为可以应用
        format_check = self._check_patch_format(patch_content)
        result["can_apply"] = format_check["valid"]
        result["errors"].extend(format_check.get("errors", []))
        
        return result
    
    def _extract_files_from_patch(self, patch_content: str) -> List[str]:
        """从补丁中提取文件路径"""
        files = []
        for line in patch_content.split('\n'):
            if line.startswith('--- a/') or line.startswith('+++ b/'):
                file_path = line.split('/', 1)[1] if '/' in line else line
                file_path = file_path.replace('a/', '').replace('b/', '')
                if file_path not in files:
                    files.append(file_path)
            elif line.startswith('diff --git'):
                parts = line.split()
                if len(parts) >= 3:
                    file_path = parts[2].replace('a/', '')
                    if file_path not in files:
                        files.append(file_path)
        return files

