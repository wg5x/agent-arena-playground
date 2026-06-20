AGENTS = {
    "finance": {"name": "冷脸财务预测师", "avatar": "财", "color": "#e45656"},
    "growth": {"name": "毒舌增长顾问", "avatar": "增", "color": "#f59e0b"},
    "manager": {"name": "会议室管理 Agent", "avatar": "管", "color": "#3f7df3"},
    "owner": {"name": "县城奶茶店老板", "avatar": "店", "color": "#12a87d"},
    "social": {"name": "小红书种草女王", "avatar": "红", "color": "#7d59d1"},
    "buyer": {"name": "甲方采购", "avatar": "采", "color": "#0f766e"},
}

INITIAL_ROOM = {
    "id": "demo",
    "title": "奶茶团购拷打局",
    "topic": "县城奶茶店要不要做抖音团购？",
    "round": 7,
    "status": "heating",
    "focus": "低价团购是否只是短期流量，还是可以设计成可复购的获客入口。",
    "heat": 3,
    "highlight": "“别拿热闹当收入。”<br />理由：短、狠、能概括当前冲突。",
    "translation": "现在真正的问题不是“要不要做抖音”，而是“能不能把团购用户变成复购用户”。",
    "saved_highlights": 3,
    "assumptions": [
        {"label": "团购用户会复购", "owner": "增长"},
        {"label": "核销后仍有毛利", "owner": "财务"},
        {"label": "县城用户愿意拍照传播", "owner": "小红书"},
    ],
    "agent_states": [
        {"name": "财务预测师", "state": "压制中"},
        {"name": "增长顾问", "state": "被挑战"},
        {"name": "甲方采购", "state": "候场"},
    ],
}

INITIAL_MESSAGES = [
    {
        "kind": "note",
        "content": "会议室管理 Agent：增长顾问连续三轮回避成本问题，下一轮优先让财务预测师发言，并准备叫甲方采购入会。",
    },
    {
        "kind": "message",
        "agent_id": "finance",
        "time": "14:22",
        "state": "speaking",
        "heat": 3,
        "content": "账呢？别拿热闹当收入。你先把核销率、复购率、毛利全摆出来。团购如果只是在亏钱买排队，那叫给平台交学费。",
        "tags": ["太狠了 128", "这句能剪 76", "要求证据"],
        "hot": True,
    },
    {
        "kind": "message",
        "agent_id": "growth",
        "time": "14:23",
        "state": "challenged",
        "content": "你不能只看单杯毛利。新店先让人知道你在那儿，低价团购是入口，不是终点。",
        "tags": ["被反驳", "未验证假设"],
    },
    {
        "kind": "message",
        "agent_id": "manager",
        "time": "14:24",
        "state": "moderating",
        "content": "凡人翻译：现在真正的问题不是“要不要做抖音”，而是“能不能把团购用户变成复购用户”。下一轮我会要求增长顾问给出转化路径。",
        "tags": ["阶段解释", "争议焦点"],
        "manager": True,
    },
    {
        "kind": "message",
        "agent_id": "owner",
        "time": "14:25",
        "state": "heated",
        "content": "我愿意试，但我不想做成“越忙越穷”。你们给我一个不亏的打法。",
        "tags": ["真实约束", "老板视角"],
    },
]

SCRIPTED_STEPS = [
    {
        "round": 8,
        "messages": [
            {
                "kind": "message",
                "agent_id": "growth",
                "time": "14:26",
                "state": "answering",
                "content": "可以。第一周只做两款引流品，不全店打折；团购券必须绑定第二杯加价购，核销现场引导进社群。你要的是到店，不是把利润送走。",
                "tags": ["给方案", "复购路径"],
            }
        ],
        "focus": "增长顾问开始把低价团购拆成“引流品 + 到店转化 + 社群复购”。",
        "status": "debating",
        "heat": 2,
        "assumptions": [
            {"label": "第二杯加价购能提高客单", "owner": "增长"},
            {"label": "社群承接能带来复购", "owner": "增长"},
            {"label": "引流品不会稀释主力产品", "owner": "财务待审"},
        ],
        "agent_states": [
            {"name": "增长顾问", "state": "给方案"},
            {"name": "财务预测师", "state": "准备验算"},
            {"name": "县城奶茶店老板", "state": "开始接受"},
            {"name": "甲方采购", "state": "候场"},
        ],
        "highlight": "“你要的是到店，不是把利润送走。”<br />理由：一句话区分了增长和补贴。",
        "translation": "增长顾问终于从喊口号转向具体打法，但这个打法还没经过成本验算。",
    },
    {
        "round": 9,
        "messages": [
            {
                "kind": "note",
                "content": "会议室管理 Agent：方案已经出现，但缺少供应商和采购侧约束。叫“甲方采购”入会。",
            },
            {
                "kind": "message",
                "agent_id": "buyer",
                "time": "14:27",
                "state": "joining",
                "content": "我刚进来就听见第二杯加价购。先问一句：你们杯子、封口膜、外卖袋这些耗材涨价算了吗？别最后奶茶没亏，耗材把你吃了。",
                "tags": ["新人物入会", "成本约束"],
                "hot": True,
            },
        ],
        "focus": "讨论从营销打法转向真实成本结构：原料、耗材、履约成本是否被低估。",
        "status": "heating",
        "heat": 3,
        "assumptions": [
            {"label": "团购券核销后仍有毛利", "owner": "财务"},
            {"label": "耗材成本没有显著吞噬利润", "owner": "采购质疑"},
            {"label": "第二杯加价购能提高客单", "owner": "增长"},
        ],
        "agent_states": [
            {"name": "甲方采购", "state": "新入会"},
            {"name": "财务预测师", "state": "获得盟友"},
            {"name": "增长顾问", "state": "再次被压"},
            {"name": "小红书种草女王", "state": "等待内容角度"},
        ],
        "highlight": "“别最后奶茶没亏，耗材把你吃了。”<br />理由：新人物一入会就扩大了成本问题。",
        "translation": "采购角色让问题更接地气：不是只算奶茶原料，还要算杯子、袋子、平台和履约。",
    },
    {
        "round": 10,
        "messages": [
            {
                "kind": "message",
                "agent_id": "social",
                "time": "14:28",
                "state": "speaking",
                "content": "你们都在算成本，但县城传播不是靠便宜本身。团购页要卖一个“带朋友来打卡”的理由，不然用户喝完就走，连照片都不拍。",
                "tags": ["内容视角", "传播假设"],
            }
        ],
        "focus": "新增争议：团购能不能制造社交传播，而不是只完成低价交易。",
        "status": "debating",
        "heat": 2,
        "assumptions": [
            {"label": "县城用户愿意为打卡传播", "owner": "小红书"},
            {"label": "团购页能承载社交理由", "owner": "小红书"},
            {"label": "传播不会进一步拉低毛利", "owner": "财务待审"},
        ],
        "agent_states": [
            {"name": "小红书种草女王", "state": "切内容角度"},
            {"name": "增长顾问", "state": "获得支援"},
            {"name": "财务预测师", "state": "要求数据"},
            {"name": "县城奶茶店老板", "state": "关注执行难度"},
        ],
        "highlight": "“便宜不能让人拍照，理由才会。”<br />理由：把营销问题从价格转成内容动机。",
        "translation": "小红书角色把战场从成本表拉到传播动机：低价只是入口，用户为什么愿意发出来才是另一半。",
    },
    {
        "round": 11,
        "messages": [
            {
                "kind": "message",
                "agent_id": "manager",
                "time": "14:29",
                "state": "summarizing",
                "content": "阶段总结：可以试团购，但不能全店打折。建议只选两款引流品，先跑 7 天，记录核销率、第二杯转化率、社群留存和耗材成本。下一轮讨论试验指标。",
                "tags": ["阶段总结", "收敛方案"],
                "manager": True,
            }
        ],
        "focus": "从是否做团购，收敛到如何用 7 天小实验验证团购是否值得继续。",
        "status": "cooling",
        "heat": 1,
        "assumptions": [
            {"label": "7 天数据足够判断初步方向", "owner": "管理"},
            {"label": "两款引流品能控制亏损", "owner": "财务"},
            {"label": "社群留存可被追踪", "owner": "增长"},
        ],
        "agent_states": [
            {"name": "会议室管理 Agent", "state": "阶段总结"},
            {"name": "财务预测师", "state": "接受小实验"},
            {"name": "增长顾问", "state": "需要给指标"},
            {"name": "甲方采购", "state": "补充成本项"},
        ],
        "highlight": "“可以试，但不能全店打折。”<br />理由：把争论压缩成可执行边界。",
        "translation": "这一轮已经有结论雏形：不是盲目做，也不是完全不做，而是用小范围实验验证。",
    },
    {
        "round": 12,
        "messages": [
            {
                "kind": "message",
                "agent_id": "finance",
                "time": "14:30",
                "state": "checking",
                "heat": 2,
                "content": "我接受 7 天试验，但指标必须写死：单杯毛利不能低于 35%，核销用户二次消费率低于 18% 就停。别用“曝光不错”糊弄自己。",
                "tags": ["设红线", "财务约束"],
                "hot": True,
            }
        ],
        "focus": "财务预测师把试验方案变成可停止的指标红线。",
        "status": "cooling",
        "heat": 2,
        "assumptions": [
            {"label": "35% 单杯毛利是最低安全线", "owner": "财务"},
            {"label": "18% 二次消费率可作为继续门槛", "owner": "财务"},
            {"label": "曝光不能替代经营指标", "owner": "管理"},
        ],
        "agent_states": [
            {"name": "财务预测师", "state": "设红线"},
            {"name": "增长顾问", "state": "需要接指标"},
            {"name": "县城奶茶店老板", "state": "等待结论"},
            {"name": "会议室管理 Agent", "state": "控场"},
        ],
        "highlight": "“别用曝光不错糊弄自己。”<br />理由：切断虚荣指标。",
        "translation": "财务把讨论拉回经营指标：不是有没有热度，而是热度能不能变成可持续收入。",
    },
    {
        "round": 13,
        "messages": [
            {
                "kind": "message",
                "agent_id": "owner",
                "time": "14:31",
                "state": "deciding",
                "content": "那我能接受。两款引流品、7 天、每天看核销和二次消费。超过红线就继续，不行就停，不拿整家店陪跑。",
                "tags": ["老板拍板", "小实验"],
            }
        ],
        "focus": "老板接受小实验，但明确不会让整个门店承担无限风险。",
        "status": "cooling",
        "heat": 1,
        "assumptions": [
            {"label": "老板能每天记录关键指标", "owner": "执行"},
            {"label": "活动范围能被严格限制", "owner": "管理"},
            {"label": "试验失败能及时停止", "owner": "财务"},
        ],
        "agent_states": [
            {"name": "县城奶茶店老板", "state": "拍板试验"},
            {"name": "财务预测师", "state": "接受"},
            {"name": "增长顾问", "state": "准备执行方案"},
            {"name": "甲方采购", "state": "补成本清单"},
        ],
        "highlight": "“不拿整家店陪跑。”<br />理由：表达了小实验的风险边界。",
        "translation": "老板接受的不是团购本身，而是一个可控、可停、可复盘的小实验。",
    },
    {
        "round": 14,
        "messages": [
            {
                "kind": "note",
                "content": "会议室管理 Agent：当前争论已从立场冲突进入执行方案，准备降温并生成会议结论。",
            },
            {
                "kind": "message",
                "agent_id": "manager",
                "time": "14:32",
                "state": "summarizing",
                "content": "最终建议：做 7 天有限团购实验。只上两款引流品；记录核销率、二次消费率、单杯毛利、耗材成本和社群留存；第 3 天中检，第 7 天决定是否继续。",
                "tags": ["最终建议", "可执行结论"],
                "manager": True,
            },
        ],
        "focus": "会议形成第一版可执行结论：有限团购实验 + 明确指标 + 中途复盘。",
        "status": "summarizing",
        "heat": 1,
        "assumptions": [
            {"label": "第 3 天能发现明显亏损信号", "owner": "管理"},
            {"label": "第 7 天能判断是否继续", "owner": "管理"},
            {"label": "指标记录不会增加过多执行负担", "owner": "执行"},
        ],
        "agent_states": [
            {"name": "会议室管理 Agent", "state": "输出结论"},
            {"name": "财务预测师", "state": "验收指标"},
            {"name": "增长顾问", "state": "负责转化路径"},
            {"name": "县城奶茶店老板", "state": "准备执行"},
        ],
        "highlight": "“第 3 天中检，第 7 天决定是否继续。”<br />理由：给出清晰节奏。",
        "translation": "这场会议已经从吵架变成方案：先小规模试，不用情绪决定做不做。",
    },
    {
        "round": 15,
        "messages": [
            {
                "kind": "message",
                "agent_id": "social",
                "time": "14:33",
                "state": "closing",
                "content": "补一句：团购页别写“全城最低价”，写“下班带同事来喝第二杯”。便宜是钩子，场景才是传播理由。",
                "tags": ["收尾补充", "内容建议"],
            }
        ],
        "focus": "内容侧补充包装话术，让团购不只像低价甩卖。",
        "status": "finished",
        "heat": 0,
        "assumptions": [
            {"label": "场景文案比低价文案更利于传播", "owner": "小红书"},
            {"label": "同事场景适合县城奶茶店", "owner": "待验证"},
            {"label": "最终方案可进入试验准备", "owner": "管理"},
        ],
        "agent_states": [
            {"name": "小红书种草女王", "state": "收尾补充"},
            {"name": "会议室管理 Agent", "state": "准备结束"},
            {"name": "县城奶茶店老板", "state": "拿到方案"},
            {"name": "其他人物", "state": "旁听"},
        ],
        "highlight": "“便宜是钩子，场景才是传播理由。”<br />理由：适合作为短视频标题或会议摘录。",
        "translation": "最后一轮把方案包装成用户能理解的消费场景，避免只靠低价吸引一次性用户。",
    },
]
