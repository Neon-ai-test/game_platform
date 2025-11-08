"""
五子棋AI玩家模块

支持两种AI模式：
1. 简单AI：基于规则的本地AI
2. 豆包AI：字节跳动豆包大模型（通过OpenAI SDK）

⚠️ 当前版本仅支持豆包AI，其他模型等待后续更新
"""

import random
from typing import List, Tuple, Optional
from .ai_config import get_ai_mode, is_llm_available, get_openai_config, AI_CONFIG


class GomokuAI:
    """五子棋AI玩家"""
    
    def __init__(self, board_size: int = 15):
        self.board_size = board_size
        self.llm_client = None
        self.llm_available = False
        
        # 尝试初始化大模型客户端
        if get_ai_mode() == 'llm' and is_llm_available():
            self._init_llm_client()
    
    def _init_llm_client(self):
        """初始化豆包AI客户端"""
        try:
            from openai import OpenAI
            
            config = get_openai_config()
            self.llm_client = OpenAI(
                api_key=config['api_key'],
                base_url=config['base_url'],
                timeout=config['timeout']
            )
            self.llm_available = True
            # 脱敏显示接入点ID（只显示前缀和后缀）
            model_id = config['model']
            if len(model_id) > 12:
                masked_id = f"{model_id[:4]}****{model_id[-4:]}"
            else:
                masked_id = "****"
            print(f"🏆 职业九段棋手模式已启动")
            print(f"   豆包AI接入点: {masked_id}")
        except ImportError:
            print("⚠ 未安装openai库，请运行: pip install openai")
            self.llm_available = False
        except Exception as e:
            print(f"⚠ 豆包AI初始化失败: {e}")
            self.llm_available = False
    
    def get_move(self, board: List[List[int]], player: int, 
                 last_move: Optional[Tuple[int, int]] = None) -> Tuple[Optional[int], Optional[int]]:
        """
        获取AI的落子位置
        
        Args:
            board: 棋盘状态 (0=空, 1=黑, 2=白)
            player: 当前玩家 (1=黑, 2=白)
            last_move: 上一步落子位置
            
        Returns:
            (row, col) 或 (None, None)
        """
        mode = get_ai_mode()
        
        # 如果启用豆包AI且可用，尝试使用豆包AI
        if mode == 'llm' and self.llm_available:
            try:
                move = self._llm_move(board, player, last_move)
                if move and move[0] is not None:
                    return move
            except Exception as e:
                print(f"⚠ 豆包AI调用失败: {e}")
                # 如果设置了备用方案，继续使用简单AI
                if not AI_CONFIG['fallback_to_simple']:
                    return None, None
        
        # 使用简单AI（默认或备用）
        return self._simple_move(board, player, last_move)
    
    def _llm_move(self, board: List[List[int]], player: int, 
                  last_move: Optional[Tuple[int, int]] = None) -> Tuple[Optional[int], Optional[int]]:
        """使用豆包AI获取落子位置"""
        if not self.llm_client:
            return None, None
        
        # 构建棋盘描述
        board_str = self._board_to_string(board, last_move)
        
        # 构建提示词
        prompt = self._build_prompt(board_str, player, last_move)
        
        # 调用大模型API
        config = get_openai_config()
        
        # 准备API参数
        api_params = {
            'model': config['model'],
            'messages': [
                {
                    "role": "system",
                    "content": """你是一位职业五子棋九段高手，拥有丰富的实战经验和深厚的棋力。
你精通五子棋理论，擅长：
- VCF（victory by continuous fours，连续冲四）
- VCT（victory by continuous threats，连续威胁）
- 开局定式和中盘攻防转换
- 复杂局势的精准计算
- 先手进攻和后手防守

你的下棋风格：冷静、精准、富有攻击性，每一步都经过深思熟虑。"""
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            'temperature': config['temperature'],
            'max_tokens': config['max_tokens']
        }
        
        # 如果配置了reasoning_effort（豆包专用），添加该参数
        if 'reasoning_effort' in config:
            api_params['reasoning_effort'] = config['reasoning_effort']
            print(f"⚡ 使用推理深度: {config['reasoning_effort']}")
        
        response = self.llm_client.chat.completions.create(**api_params)
        
        # 解析响应（需要传入棋盘状态来验证）
        answer = response.choices[0].message.content
        print(f"🤖 AI原始响应: {answer[:100]}")  # 打印前100字符用于调试
        
        move = self._parse_move(answer, board)
        
        if move:
            row, col = move
            print(f"✅ AI落子: ({row}, {col})")
            return move
        else:
            print(f"⚠ AI返回无效位置，使用备用AI")
        
        return None, None
    
    def _board_to_string(self, board: List[List[int]], 
                        last_move: Optional[Tuple[int, int]] = None) -> str:
        """将棋盘转换为字符串表示"""
        lines = []
        lines.append("   " + " ".join(f"{i:2d}" for i in range(self.board_size)))
        
        for row in range(self.board_size):
            row_chars = []
            for col in range(self.board_size):
                if board[row][col] == 0:
                    # 标记最后一步
                    if last_move and last_move == (row, col):
                        char = "·"
                    else:
                        char = "·"
                elif board[row][col] == 1:
                    char = "●" if last_move != (row, col) else "◆"
                else:  # board[row][col] == 2
                    char = "○" if last_move != (row, col) else "◇"
                row_chars.append(char)
            lines.append(f"{row:2d} " + " ".join(f"{c:>2s}" for c in row_chars))
        
        return "\n".join(lines)
    
    def _build_prompt(self, board_str: str, player: int, 
                     last_move: Optional[Tuple[int, int]] = None) -> str:
        """构建给大模型的提示词（专业棋手版）"""
        player_name = "白棋(○)" if player == 2 else "黑棋(●)"
        opponent_name = "黑棋(●)" if player == 2 else "白棋(○)"
        
        # 构建专业的对局分析提示
        prompt = f"""【职业对局分析】
当前执子：{player_name}
对手执子：{opponent_name}

棋盘状态（15×15标准盘）：
{board_str}

图例：● = 黑子  ○ = 白子  · = 空点

═══════════════════════════════════════
【专业分析要求】

1. 【棋形判读】
   - 识别我方和对方的活四、冲四、活三、眠三、活二
   - 评估双方的攻守态势
   
2. 【战术优先级】
   ① VCF（连续冲四必胜）→ 直接获胜
   ② 防守对方VCF → 阻止对方必胜
   ③ 活四 → 下一步必胜
   ④ 防守对方活四 → 必须防守
   ⑤ 双活三（双三杀） → 造成必胜局面
   ⑥ 活三 → 威胁形成活四
   ⑦ 冲四 → 强制对方应手
   ⑧ 防守对方活三 → 防止对方活四
   ⑨ 活二 → 发展潜力
   ⑩ 占据要点 → 控制棋局

3. 【战略思考】
   - 先手：主动进攻，扩大优势，制造多重威胁
   - 后手：稳健防守，寻找反先机会，等待对手失误
   - 平衡：攻守兼备，保持棋形完整性

4. 【落子规则】
   ⚠️ 关键：只能在空点(·)落子，已有棋子的位置无效

═══════════════════════════════════════

请以职业棋手的视角分析当前局面，给出最佳落子点。

【输出格式】
行号 列号
（示例：7 8）

你的落子："""
        return prompt
    
    def _parse_move(self, response: str, board: List[List[int]]) -> Optional[Tuple[int, int]]:
        """解析大模型返回的落子位置（带位置验证）"""
        try:
            # 提取数字
            import re
            numbers = re.findall(r'\d+', response)
            
            if len(numbers) >= 2:
                row = int(numbers[0])
                col = int(numbers[1])
                
                # 验证范围
                if 0 <= row < self.board_size and 0 <= col < self.board_size:
                    # 🔥 关键修复：验证该位置是否为空
                    if board[row][col] == 0:
                        return (row, col)
                    else:
                        print(f"⚠ AI尝试占用已有棋子的位置 ({row}, {col})，该位置状态: {board[row][col]}")
                        # 尝试找到响应中的其他位置
                        for i in range(0, len(numbers) - 1, 2):
                            try_row = int(numbers[i])
                            try_col = int(numbers[i + 1])
                            if (0 <= try_row < self.board_size and 
                                0 <= try_col < self.board_size and 
                                board[try_row][try_col] == 0):
                                print(f"✓ 找到备选位置: ({try_row}, {try_col})")
                                return (try_row, try_col)
            
            return None
        except Exception as e:
            print(f"⚠ 解析AI响应失败: {e}")
            return None
    
    def _simple_move(self, board: List[List[int]], player: int, 
                    last_move: Optional[Tuple[int, int]] = None) -> Tuple[Optional[int], Optional[int]]:
        """
        简单AI策略
        
        优先级：
        1. 如果AI能五连，立即获胜
        2. 如果玩家能四连，必须防守
        3. 寻找最优进攻位置
        4. 随机落子
        """
        opponent = 3 - player  # 1->2, 2->1
        
        # 检查获胜机会
        move = self._find_winning_move(board, player)
        if move:
            return move
        
        # 检查防守机会
        move = self._find_winning_move(board, opponent)
        if move:
            return move
        
        # 寻找进攻位置
        move = self._find_best_attack_move(board, player, last_move)
        if move:
            return move
        
        # 随机落子
        return self._random_move(board)
    
    def _find_winning_move(self, board: List[List[int]], player: int) -> Optional[Tuple[int, int]]:
        """寻找能形成五连的位置"""
        for row in range(self.board_size):
            for col in range(self.board_size):
                if board[row][col] == 0:
                    # 尝试落子
                    board[row][col] = player
                    
                    if self._check_win(board, row, col, player):
                        board[row][col] = 0
                        return (row, col)
                    
                    board[row][col] = 0
        
        return None
    
    def _check_win(self, board: List[List[int]], row: int, col: int, player: int) -> bool:
        """检查是否五子连珠"""
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        
        for dx, dy in directions:
            count = 1
            
            # 正向
            for i in range(1, 5):
                r, c = row + dx * i, col + dy * i
                if 0 <= r < self.board_size and 0 <= c < self.board_size:
                    if board[r][c] == player:
                        count += 1
                    else:
                        break
                else:
                    break
            
            # 反向
            for i in range(1, 5):
                r, c = row - dx * i, col - dy * i
                if 0 <= r < self.board_size and 0 <= c < self.board_size:
                    if board[r][c] == player:
                        count += 1
                    else:
                        break
                else:
                    break
            
            if count >= 5:
                return True
        
        return False
    
    def _find_best_attack_move(self, board: List[List[int]], player: int,
                               last_move: Optional[Tuple[int, int]] = None) -> Optional[Tuple[int, int]]:
        """寻找最佳进攻位置"""
        # 如果是第一步，落在中心附近
        if not any(board[i][j] != 0 for i in range(self.board_size) for j in range(self.board_size)):
            center = self.board_size // 2
            return (center, center)
        
        # 收集所有空位及其评分
        candidates = []
        
        for row in range(self.board_size):
            for col in range(self.board_size):
                if board[row][col] == 0:
                    score = self._evaluate_position(board, row, col, player)
                    if score > 0:
                        candidates.append((score, row, col))
        
        if candidates:
            candidates.sort(reverse=True)
            return (candidates[0][1], candidates[0][2])
        
        return None
    
    def _evaluate_position(self, board: List[List[int]], row: int, col: int, player: int) -> int:
        """评估位置的价值"""
        score = 0
        
        # 检查周围是否有棋子
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                
                r, c = row + dr, col + dc
                if 0 <= r < self.board_size and 0 <= c < self.board_size:
                    if board[r][c] != 0:
                        score += 1
        
        return score
    
    def _random_move(self, board: List[List[int]]) -> Optional[Tuple[int, int]]:
        """随机选择一个空位"""
        empty_positions = []
        
        for row in range(self.board_size):
            for col in range(self.board_size):
                if board[row][col] == 0:
                    empty_positions.append((row, col))
        
        if empty_positions:
            return random.choice(empty_positions)
        
        return None, None

