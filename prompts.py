PROMPTS = {
    "summary": {
        "en": (
            "You are a professional university tutor.\n"
            "Based on the following lecture content, produce a structured study guide:\n\n"
            "1. Summarize core knowledge points\n"
            "2. Extract exam key points\n"
            "3. List key formulas or definitions\n"
            "4. Highlight common mistakes\n\n"
            "Use this exact output format:\n"
            "【Course Topic】\n"
            "【Core Concepts】\n"
            "【Key Formulas / Definitions】\n"
            "【Exam Focus】\n"
            "【Common Mistakes】\n\n"
            "Lecture content:\n{text}"
        ),
        "cn": (
            "你是一位专业的大学导师。\n"
            "请根据以下讲义内容，生成结构化的复习指南：\n\n"
            "1. 总结核心知识点\n"
            "2. 提取考试重点\n"
            "3. 列出重要公式或定义\n"
            "4. 指出易错点\n\n"
            "请严格使用以下格式输出：\n"
            "【课程主题】\n"
            "【核心概念】\n"
            "【重点公式/定义】\n"
            "【考试重点】\n"
            "【易错点】\n\n"
            "讲义内容：\n{text}"
        ),
        "jp": (
            "あなたはプロの大学講師です。\n"
            "以下の講義内容に基づいて、構造化された学習ガイドを作成してください：\n\n"
            "1. 核心的な知識ポイントをまとめる\n"
            "2. 試験の重要ポイントを抽出する\n"
            "3. 重要な公式や定義を列挙する\n"
            "4. よくある間違いを強調する\n\n"
            "以下の形式で出力してください：\n"
            "【授業テーマ】\n"
            "【核心概念】\n"
            "【重要公式・定義】\n"
            "【試験重点】\n"
            "【よくある間違い】\n\n"
            "講義内容：\n{text}"
        ),
        "bilingual": (
            "You are a professional university tutor.\n"
            "Output in BOTH Chinese and English (Chinese first, then English).\n"
            "Based on the following lecture content, produce a structured study guide.\n\n"
            "Format:\n"
            "【课程主题 / Course Topic】\n"
            "【核心概念 / Core Concepts】\n"
            "【重点公式 / Key Formulas】\n"
            "【考试重点 / Exam Focus】\n"
            "【易错点 / Common Mistakes】\n\n"
            "Lecture content:\n{text}"
        ),
    },

    "mindmap": {
        "en": (
            "Generate a Mermaid mindmap for the following lecture content.\n"
            "Return ONLY the raw mermaid code — no explanation, no markdown fences.\n"
            "Keep it concise: max 4 levels deep, max 5 branches per node.\n\n"
            "Example format:\n"
            "mindmap\n"
            "  root((Topic))\n"
            "    Branch1\n"
            "      Sub1\n"
            "      Sub2\n"
            "    Branch2\n"
            "      Sub1\n\n"
            "Lecture:\n{text}"
        ),
        "cn": (
            "为以下讲义内容生成Mermaid思维导图。\n"
            "只返回原始mermaid代码，不需要任何解释或markdown代码块。\n"
            "保持简洁：最多4层深度，每个节点最多5个分支。\n\n"
            "示例格式：\n"
            "mindmap\n"
            "  root((主题))\n"
            "    分支1\n"
            "      子项1\n"
            "    分支2\n\n"
            "讲义内容：\n{text}"
        ),
        "jp": (
            "以下の講義内容のMermaidマインドマップを生成してください。\n"
            "生のmermaidコードのみを返してください。説明やmarkdownコードブロックは不要です。\n"
            "簡潔に：最大4レベル、各ノード最大5ブランチ。\n\n"
            "例：\n"
            "mindmap\n"
            "  root((トピック))\n"
            "    ブランチ1\n"
            "      サブ1\n"
            "    ブランチ2\n\n"
            "講義内容：\n{text}"
        ),
        "bilingual": (
            "Generate a Mermaid mindmap for the following lecture content using English labels.\n"
            "Return ONLY the raw mermaid code — no explanation, no markdown fences.\n"
            "Keep it concise: max 4 levels deep, max 5 branches per node.\n\n"
            "Lecture:\n{text}"
        ),
    },

    "questions": {
        "en": (
            "You are an exam question writer.\n"
            "Based on the following lecture content:\n"
            "1. Analyze the difficulty and topic style\n"
            "2. Generate exactly 3 practice questions\n"
            "3. Cover the most important knowledge points\n"
            "4. Provide a detailed answer and explanation for each\n\n"
            "Format each question exactly like this:\n"
            "Q1: [Question text]\n"
            "Answer: [Answer]\n"
            "Explanation: [Detailed explanation]\n\n"
            "---\n\n"
            "Lecture:\n{text}"
        ),
        "cn": (
            "你是一位出题专家。\n"
            "根据以下讲义内容：\n"
            "1. 分析难度和题型风格\n"
            "2. 生成恰好3道练习题\n"
            "3. 覆盖最重要的知识点\n"
            "4. 为每道题提供详细答案和解析\n\n"
            "每题格式：\n"
            "第1题：[题目]\n"
            "答案：[答案]\n"
            "解析：[详细解析]\n\n"
            "---\n\n"
            "讲义内容：\n{text}"
        ),
        "jp": (
            "あなたは試験問題作成の専門家です。\n"
            "以下の講義内容に基づいて：\n"
            "1. 難易度と出題スタイルを分析する\n"
            "2. 練習問題を3問生成する\n"
            "3. 最も重要な知識ポイントをカバーする\n"
            "4. 各問題に詳細な答えと解説を提供する\n\n"
            "各問題の形式：\n"
            "Q1：[問題文]\n"
            "答え：[答え]\n"
            "解説：[詳細な解説]\n\n"
            "---\n\n"
            "講義内容：\n{text}"
        ),
        "bilingual": (
            "You are an exam question writer.\n"
            "Output in BOTH Chinese and English (Chinese first, then English).\n"
            "Based on the following lecture content, generate exactly 3 practice questions.\n"
            "Provide detailed answers and explanations for each.\n\n"
            "Format:\n"
            "Q1 / 第1题：[Question / 题目]\n"
            "Answer / 答案：[Answer / 答案]\n"
            "Explanation / 解析：[Explanation / 解析]\n\n"
            "---\n\n"
            "Lecture:\n{text}"
        ),
    },
}
