import pytest
from app.core.chunker import DocumentChunker


def test_chunker_initialization():
    """测试分块器初始化"""
    chunker = DocumentChunker()
    assert chunker is not None
    assert chunker.chunk_size == 512
    assert chunker.overlap == 50


def test_chunk_by_headers():
    """测试按标题分块"""
    chunker = DocumentChunker()
    text = """# 一、阶段划分

**（一）长征准备阶段（1934年7月7日至1934年10月10日）**

**起点：** 1934年7月7日，中央派出红七军团北上抗日先遣队率先出发。

**终点：** 1934年10月10日中革军委发布撤离命令。

**核心特征：** 核心完成军事策应、探路开路、兵员补充、物资筹集、组织整编、舆论铺垫六大任务。

# 二、长征轨迹

**（一）长征准备阶段**

**1.核心决策轨迹（瑞金主阵地）**

1934年5月12日：瑞金沙洲坝下霄村杨氏宗祠召开中央书记处绝密会议。
"""
    chunks = chunker.chunk_document(text)
    assert len(chunks) > 0
    assert all("content" in chunk for chunk in chunks)
    assert all("metadata" in chunk for chunk in chunks)


def test_chunk_metadata():
    """测试分块元数据"""
    chunker = DocumentChunker()
    text = """# 一、阶段划分

**（一）长征准备阶段（1934年7月7日至1934年10月10日）**

**起点：** 1934年7月7日，中央派出红七军团北上抗日先遣队率先出发。
"""
    chunks = chunker.chunk_document(text)
    assert len(chunks) > 0
    metadata = chunks[0]["metadata"]
    assert "stage" in metadata
    assert "source" in metadata
    assert "header" in metadata
    assert "sub_header" in metadata
    assert "topic" in metadata
    assert "people" in metadata
    assert "time_range" in metadata
    assert "location" in metadata
    assert "keywords" in metadata


def test_extract_people():
    """测试提取人物"""
    chunker = DocumentChunker()
    text = "毛泽东、周恩来、朱德等人参加了会议。"
    people = chunker.extract_people(text)
    assert "毛泽东" in people
    assert "周恩来" in people
    assert "朱德" in people


def test_extract_time_range():
    """测试提取时间范围"""
    chunker = DocumentChunker()
    text = "1934年5月12日至1934年10月10日"
    time_range = chunker.extract_time_range(text)
    assert "1934" in time_range
