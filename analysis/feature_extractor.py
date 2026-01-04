"""
特征提取模块：从目标程序中提取静态和动态特征
"""
from typing import Dict, Any, List, Optional
from pathlib import Path
import re

class FeatureExtractor:
    """程序特征提取器"""
    
    def __init__(self):
        """初始化特征提取器"""
        pass
    
    def extract_static_features(self, source_path: Path) -> Dict[str, Any]:
        """
        提取静态特征
        
        Args:
            source_path: 源代码文件路径
            
        Returns:
            特征字典
        """
        if not source_path.exists():
            return {}
        
        try:
            source_code = source_path.read_text(encoding='utf-8', errors='ignore')
        except Exception:
            return {}
        
        features = {
            "file_size": len(source_code),
            "line_count": len(source_code.splitlines()),
            "function_count": self._count_functions(source_code),
            "complexity_indicators": self._analyze_complexity(source_code),
            "input_patterns": self._detect_input_patterns(source_code),
            "magic_bytes": self._detect_magic_bytes(source_code),
            "checksum": self._detect_checksum(source_code),
            "network_io": self._detect_network_io(source_code),
            "file_io": self._detect_file_io(source_code)
        }
        
        return features
    
    def _count_functions(self, code: str) -> int:
        """统计函数数量（简化版）"""
        # C函数定义模式（简化）
        patterns = [
            r'\w+\s+\w+\s*\([^)]*\)\s*\{',  # 标准函数定义
            r'^\s*\w+\s+[*]?\s*\w+\s*\(',   # 函数声明/定义
        ]
        count = 0
        for pattern in patterns:
            matches = re.findall(pattern, code, re.MULTILINE)
            count += len(matches)
        return max(count, code.count('int main'))
    
    def _analyze_complexity(self, code: str) -> Dict[str, Any]:
        """分析代码复杂度指标"""
        # 简单的复杂度指标
        nested_levels = self._count_max_nesting(code)
        loop_count = code.count('for ') + code.count('while ') + code.count('do {')
        branch_count = code.count('if ') + code.count('switch ') + code.count('case ')
        
        complexity_score = nested_levels * 2 + loop_count + branch_count
        
        return {
            "max_nesting": nested_levels,
            "loop_count": loop_count,
            "branch_count": branch_count,
            "complexity_score": complexity_score,
            "complexity_level": "高" if complexity_score > 50 else "中" if complexity_score > 20 else "低"
        }
    
    def _count_max_nesting(self, code: str) -> int:
        """计算最大嵌套层级"""
        max_depth = 0
        current_depth = 0
        
        for char in code:
            if char == '{':
                current_depth += 1
                max_depth = max(max_depth, current_depth)
            elif char == '}':
                current_depth = max(0, current_depth - 1)
        
        return max_depth
    
    def _detect_input_patterns(self, code: str) -> List[str]:
        """检测输入处理模式"""
        patterns = []
        code_lower = code.lower()
        
        # 文件格式相关
        if any(keyword in code_lower for keyword in ['png', 'jpeg', 'jpg', 'gif', 'bmp']):
            patterns.append("图像文件处理")
        if any(keyword in code_lower for keyword in ['zip', 'gzip', 'tar', 'rar']):
            patterns.append("压缩文件处理")
        if 'xml' in code_lower or 'json' in code_lower:
            patterns.append("结构化数据解析")
        if any(keyword in code_lower for keyword in ['http', 'tcp', 'udp', 'socket']):
            patterns.append("网络协议处理")
        if 'argv' in code or 'argc' in code:
            patterns.append("命令行参数")
        
        return patterns if patterns else ["通用输入"]
    
    def _detect_magic_bytes(self, code: str) -> bool:
        """检测是否存在magic bytes检查"""
        # 常见的magic bytes模式
        patterns = [
            r'0x[0-9a-fA-F]{2}\s*,\s*0x[0-9a-fA-F]{2}',  # 字节序列
            r'\\x[0-9a-fA-F]{2}',  # 十六进制转义
            r'"[\\x0-9a-fA-F]{4,}"',  # 字符串中的magic bytes
        ]
        
        for pattern in patterns:
            if re.search(pattern, code):
                return True
        
        # 检查常见的文件签名
        magic_keywords = ['png', 'gif89a', 'jfif', 'pdf', 'zip', 'elf']
        code_lower = code.lower()
        for keyword in magic_keywords:
            if keyword in code_lower and ('signature' in code_lower or 'header' in code_lower):
                return True
        
        return False
    
    def _detect_checksum(self, code: str) -> bool:
        """检测是否存在校验和计算"""
        checksum_keywords = ['checksum', 'crc', 'crc32', 'md5', 'sha', 'hash', 'adler32']
        code_lower = code.lower()
        return any(keyword in code_lower for keyword in checksum_keywords)
    
    def _detect_network_io(self, code: str) -> bool:
        """检测网络I/O操作"""
        network_keywords = ['socket', 'recv', 'send', 'connect', 'bind', 'listen', 'accept']
        code_lower = code.lower()
        return any(keyword in code_lower for keyword in network_keywords)
    
    def _detect_file_io(self, code: str) -> bool:
        """检测文件I/O操作"""
        file_keywords = ['fopen', 'open', 'read', 'write', 'fread', 'fwrite', 'mmap']
        code_lower = code.lower()
        return any(keyword in code_lower for keyword in file_keywords)
    
    def format_features_for_agent(self, features: Dict[str, Any]) -> str:
        """将特征格式化为Agent可理解的文本"""
        lines = []
        lines.append("静态特征分析结果：")
        lines.append(f"  文件大小: {features.get('file_size', 0)} 字节")
        lines.append(f"  代码行数: {features.get('line_count', 0)} 行")
        lines.append(f"  函数数量: {features.get('function_count', 0)} 个")
        
        complexity = features.get('complexity_indicators', {})
        lines.append(f"  复杂度等级: {complexity.get('complexity_level', '未知')}")
        lines.append(f"  最大嵌套: {complexity.get('max_nesting', 0)} 层")
        lines.append(f"  循环数量: {complexity.get('loop_count', 0)} 个")
        lines.append(f"  分支数量: {complexity.get('branch_count', 0)} 个")
        
        input_patterns = features.get('input_patterns', [])
        lines.append(f"  输入模式: {', '.join(input_patterns)}")
        lines.append(f"  存在Magic Bytes: {'是' if features.get('magic_bytes') else '否'}")
        lines.append(f"  存在校验和: {'是' if features.get('checksum') else '否'}")
        lines.append(f"  网络I/O: {'是' if features.get('network_io') else '否'}")
        lines.append(f"  文件I/O: {'是' if features.get('file_io') else '否'}")
        
        return "\n".join(lines)

