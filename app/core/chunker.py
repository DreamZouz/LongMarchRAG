import re
from typing import List, Dict, Any


class DocumentChunker:
    """文档分块器"""

    def __init__(self, chunk_size: int = 512, overlap: int = 50):
        self.chunk_size = chunk_size
        self.overlap = overlap
        # 常见人物列表
        self.known_people = [
            "毛泽东", "周恩来", "朱德", "博古", "张闻天", "王稼祥",
            "彭德怀", "林彪", "聂荣臻", "刘伯承", "贺龙", "任弼时",
            "萧克", "王震", "陈毅", "项英", "张国焘", "徐向前",
            "陈昌浩", "李德", "寻淮洲", "乐少华", "粟裕", "陈树湘",
            "刘少奇", "陈云", "杨尚昆", "叶剑英", "李富春", "邓发",
            "凯丰", "蔡树藩", "李维汉", "罗瑞卿", "朱瑞", "袁国平",
            "张纯清", "傅钟", "何畏", "李先念", "周纯全", "关向应",
            "肖克", "张子意", "李达", "程子华", "郑位三", "刘湘",
            "陈济棠", "何键", "白崇禧", "李宗仁", "蒋介石", "张学良",
            "杨虎城", "王家烈", "孙渡", "郭勋祺", "小叶丹", "刘建绪",
            "廖磊", "胡宗南", "薛岳", "潘汉年", "何长工"
        ]

    def chunk_document(self, text: str, source: str = "知识库文档汇总版.md") -> List[Dict[str, Any]]:
        """将文档分块"""
        chunks = []

        # 按一级标题分割
        sections = re.split(r'^# ', text, flags=re.MULTILINE)

        for section in sections:
            if not section.strip():
                continue

            # 提取一级标题
            lines = section.strip().split('\n')
            header = lines[0].strip() if lines else ""

            # 按二级标题分割
            subsections = re.split(r'^## ', section, flags=re.MULTILINE)

            for subsection in subsections:
                if not subsection.strip():
                    continue

                # 提取二级标题
                sub_lines = subsection.strip().split('\n')
                sub_header = sub_lines[0].strip() if sub_lines else ""

                # 按三级标题分割
                sub_subsections = re.split(r'^### ', subsection, flags=re.MULTILINE)

                for sub_subsection in sub_subsections:
                    if not sub_subsection.strip():
                        continue

                    content = sub_subsection.strip()
                    if len(content) < 50:  # 太短的内容跳过
                        continue

                    # 提取元数据
                    metadata = self._extract_metadata(content, header, sub_header, source)

                    # 如果内容太长，进一步分块
                    if len(content) > self.chunk_size:
                        sub_chunks = self._split_long_content(content, metadata)
                        chunks.extend(sub_chunks)
                    else:
                        chunks.append({
                            "content": content,
                            "metadata": metadata
                        })

        return chunks

    def _extract_metadata(self, content: str, header: str, sub_header: str, source: str) -> Dict[str, Any]:
        """提取元数据"""
        metadata = {
            "source": source,
            "header": header,
            "sub_header": sub_header,
            "stage": self._extract_stage(header, sub_header),
            "topic": self._extract_topic(content, sub_header),
            "people": self.extract_people(content),
            "time_range": self.extract_time_range(content),
            "location": self._extract_location(content),
            "keywords": self._extract_keywords(content)
        }
        return metadata

    def _extract_stage(self, header: str, sub_header: str) -> str:
        """提取长征阶段"""
        stage_keywords = {
            "准备阶段": "长征准备阶段",
            "失利阶段": "长征失利阶段",
            "转折阶段": "长征转折阶段",
            "北上": "坚持北上和南下分裂阶段",
            "南下": "坚持北上和南下分裂阶段",
            "发展巩固": "发展巩固和南下受挫阶段",
            "大会师": "大会师阶段"
        }

        text = header + " " + sub_header
        for keyword, stage in stage_keywords.items():
            if keyword in text:
                return stage
        return "未分类"

    def _extract_topic(self, content: str, sub_header: str) -> str:
        """提取主题分类"""
        topic_keywords = {
            "会议": "会议",
            "战役": "战役",
            "战斗": "战斗",
            "会师": "会师",
            "决策": "决策",
            "行军": "行军",
            "整编": "整编",
            "谈判": "谈判"
        }

        text = content + " " + sub_header
        for keyword, topic in topic_keywords.items():
            if keyword in text:
                return topic
        return "其他"

    def extract_people(self, text: str) -> List[str]:
        """提取人物"""
        found_people = []
        for person in self.known_people:
            if person in text:
                found_people.append(person)
        return found_people

    def extract_time_range(self, text: str) -> str:
        """提取时间范围"""
        # 匹配日期模式
        date_pattern = r'(\d{4}年\d{1,2}月\d{1,2}日)'
        dates = re.findall(date_pattern, text)

        if len(dates) >= 2:
            return f"{dates[0]}至{dates[-1]}"
        elif len(dates) == 1:
            return dates[0]
        else:
            # 尝试匹配年月
            year_month_pattern = r'(\d{4}年\d{1,2}月)'
            year_months = re.findall(year_month_pattern, text)
            if len(year_months) >= 2:
                return f"{year_months[0]}至{year_months[-1]}"
            elif len(year_months) == 1:
                return year_months[0]
        return ""

    def _extract_location(self, content: str) -> str:
        """提取地点"""
        # 常见地点
        locations = [
            "瑞金", "于都", "遵义", "延安", "会宁", "将台堡",
            "吴起镇", "懋功", "甘孜", "毛儿盖", "巴西", "俄界",
            "榜罗镇", "永坪镇", "泸定桥", "大渡河", "金沙江",
            "湘江", "乌江", "赤水河", "夹金山", "六盘山",
            "娄山关", "腊子口", "彝海", "安顺场"
        ]

        found_locations = []
        for location in locations:
            if location in content:
                found_locations.append(location)

        return "、".join(found_locations[:3]) if found_locations else ""

    def _extract_keywords(self, content: str) -> List[str]:
        """提取关键词"""
        keywords = []
        keyword_patterns = [
            r'会议', r'战役', r'战斗', r'会师', r'长征', r'红军',
            r'突围', r'转移', r'北上', r'南下', r'分裂', r'遵义',
            r'湘江', r'赤水', r'金沙江', r'大渡河', r'泸定桥'
        ]

        for pattern in keyword_patterns:
            if re.search(pattern, content):
                keywords.append(pattern)

        return keywords[:5]  # 最多返回5个关键词

    def _split_long_content(self, content: str, metadata: Dict[str, Any]) -> List[Dict[str, Any]]:
        """分割过长的内容"""
        chunks = []
        sentences = re.split(r'[。！？]', content)
        current_chunk = ""
        chunk_index = 0
        overlap_text = ""

        for sentence in sentences:
            if not sentence.strip():
                continue

            if len(current_chunk) + len(sentence) > self.chunk_size:
                if current_chunk:
                    chunk_metadata = metadata.copy()
                    chunk_metadata["chunk_id"] = f"{metadata.get('stage', 'unknown')}_{chunk_index}"
                    chunks.append({
                        "content": current_chunk.strip(),
                        "metadata": chunk_metadata
                    })
                    chunk_index += 1
                    # 保留上一个块末尾的overlap字符作为下一个块的开头
                    overlap_text = current_chunk[-self.overlap:] if len(current_chunk) > self.overlap else current_chunk
                current_chunk = overlap_text + sentence
            else:
                current_chunk += sentence + "。"

        # 处理最后一个块
        if current_chunk.strip():
            chunk_metadata = metadata.copy()
            chunk_metadata["chunk_id"] = f"{metadata.get('stage', 'unknown')}_{chunk_index}"
            chunks.append({
                "content": current_chunk.strip(),
                "metadata": chunk_metadata
            })

        return chunks
