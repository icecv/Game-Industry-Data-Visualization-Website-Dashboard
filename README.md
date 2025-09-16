# 游戏产业数据可视化仪表盘

一个基于Panel和Folium的交互式地图应用，展示全球游戏产业分布与各国经济发展数据的关系。

## 项目概述

这是一个完整的数据可视化仪表盘，包含以下核心组件：
- **IGDB游戏数据API** - 获取2014-2024年全球热门游戏信息
- **世界银行数据API** - 获取各国GDP和互联网普及率数据
- **交互式地图界面** - 基于Folium的可视化地图展示
- **多维度数据分析** - 支持游戏数量、GDP、互联网使用率三种视角

## 环境要求

- Python 3.8+
- IGDB API密钥（需要Twitch开发者账号）
- Mapbox访问令牌（可选，用于自定义地图样式）

## 使用方式

**安装依赖**
```bash
pip install -r requirements.txt
```

**配置API密钥**
在`api_game_data.py`中设置：
```python
CLIENT_ID = "your_igdb_client_id_here"
CLIENT_SECRET = "your_igdb_client_secret_here"
```

**启动应用**
```bash
python main.py
```
访问 `http://localhost:5007` 查看仪表盘，程序会自动导出`dashboard.html`静态文件。

## 文件介绍

- **main.py** - 应用程序入口，整合数据获取和界面展示
- **api_game_data.py** - IGDB游戏数据API调用和处理逻辑
- **api_world_data.py** - 世界银行经济数据API调用和处理逻辑
- **webmap.py** - 基于Panel和Folium的交互式地图界面
- **requirements.txt** - Python依赖包列表

## 数据来源

**游戏数据（IGDB API）**
- 每年评分最高的30款游戏
- 游戏名称、发布日期、开发公司、所属国家/城市
- 游戏封面图片、类型标签

**经济数据（世界银行API）**
- GDP总量（2014-2023年官方数据 + 2024年手动补充）
- 互联网普及率（人口百分比）
- 覆盖26个主要游戏产业国家

## 功能特性

**交互式地图**
- 年份选择器（2014-2024）
- 数据类型切换（游戏数量/GDP/互联网使用率）
- 颜色编码的国家数据可视化
- 鼠标悬停显示详细信息

**游戏标记**
- 可选择显示/隐藏游戏开发城市标记
- 点击标记查看该城市所有热门游戏
- 游戏封面图片和详细信息展示

**数据处理**
- 自动获取城市坐标（OpenStreetMap Nominatim API）
- 智能缓存减少重复请求
- 国家名称映射和数据清洗
