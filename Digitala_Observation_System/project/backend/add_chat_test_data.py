import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.database import SessionLocal
from models.user import User
from models.chat import ChatRoom, ChatRoomMember, ChatMessage, RoomType, MemberRole, MessageStatus
from dao.user_dao import UserDao

def add_chat_test_data():
    db = SessionLocal()
    try:
        # 获取测试用户
        admin = db.query(User).filter(User.username == "admin").first()
        lihua = db.query(User).filter(User.username == "lihua").first()
        wangfang = db.query(User).filter(User.username == "wangfang").first()
        zhaoqiang = db.query(User).filter(User.username == "zhaoqiang").first()
        chenmin = db.query(User).filter(User.username == "chenmin").first()

        if not all([admin, lihua, wangfang, zhaoqiang, chenmin]):
            print("请先运行 add_test_data.py 添加测试用户")
            return

        users = [admin, lihua, wangfang, zhaoqiang, chenmin]

        # ============ 1. 创建单聊房间 ============
        # admin <-> lihua
        room1 = ChatRoom(name=None, room_type=RoomType.private, created_by=admin.id)
        db.add(room1)
        db.commit()
        db.refresh(room1)
        ChatRoomMember(room_id=room1.id, user_id=admin.id, role=MemberRole.member)
        ChatRoomMember(room_id=room1.id, user_id=lihua.id, role=MemberRole.member)
        db.add_all([
            ChatRoomMember(room_id=room1.id, user_id=admin.id, role=MemberRole.member),
            ChatRoomMember(room_id=room1.id, user_id=lihua.id, role=MemberRole.member),
        ])

        # lihua <-> wangfang
        room2 = ChatRoom(name=None, room_type=RoomType.private, created_by=lihua.id)
        db.add(room2)
        db.commit()
        db.refresh(room2)
        db.add_all([
            ChatRoomMember(room_id=room2.id, user_id=lihua.id, role=MemberRole.member),
            ChatRoomMember(room_id=room2.id, user_id=wangfang.id, role=MemberRole.member),
        ])

        # zhaoqiang <-> chenmin
        room3 = ChatRoom(name=None, room_type=RoomType.private, created_by=zhaoqiang.id)
        db.add(room3)
        db.commit()
        db.refresh(room3)
        db.add_all([
            ChatRoomMember(room_id=room3.id, user_id=zhaoqiang.id, role=MemberRole.member),
            ChatRoomMember(room_id=room3.id, user_id=chenmin.id, role=MemberRole.member),
        ])

        # ============ 2. 创建群聊房间 ============
        # 数据交流群（所有人）
        group1 = ChatRoom(
            name="数据交流大群",
            room_type=RoomType.group,
            description="数智瞭望系统数据交流讨论群",
            created_by=admin.id
        )
        db.add(group1)
        db.commit()
        db.refresh(group1)

        for u in users:
            role = MemberRole.owner if u.id == admin.id else MemberRole.member
            db.add(ChatRoomMember(room_id=group1.id, user_id=u.id, role=role))

        # 技术研发组
        group2 = ChatRoom(
            name="技术研发组",
            room_type=RoomType.group,
            description="技术研发相关讨论",
            created_by=zhaoqiang.id
        )
        db.add(group2)
        db.commit()
        db.refresh(group2)

        db.add_all([
            ChatRoomMember(room_id=group2.id, user_id=zhaoqiang.id, role=MemberRole.owner),
            ChatRoomMember(room_id=group2.id, user_id=chenmin.id, role=MemberRole.member),
            ChatRoomMember(room_id=group2.id, user_id=lihua.id, role=MemberRole.member),
        ])

        # 政务数据组
        group3 = ChatRoom(
            name="政务数据组",
            room_type=RoomType.group,
            description="政务数据采集与治理讨论",
            created_by=wangfang.id
        )
        db.add(group3)
        db.commit()
        db.refresh(group3)

        db.add_all([
            ChatRoomMember(room_id=group3.id, user_id=wangfang.id, role=MemberRole.owner),
            ChatRoomMember(room_id=group3.id, user_id=admin.id, role=MemberRole.member),
            ChatRoomMember(room_id=group3.id, user_id=lihua.id, role=MemberRole.member),
        ])

        db.commit()

        # ============ 3. 添加聊天消息 ============
        from datetime import datetime, timedelta
        base_time = datetime.now() - timedelta(hours=2)

        # 单聊消息: admin <-> lihua
        msgs_room1 = [
            (admin.id, "你好，最近数据清洗进展如何？", base_time),
            (lihua.id, "已经完成了政务数据的初步清洗，合格率达到了95%以上", base_time + timedelta(minutes=5)),
            (admin.id, "不错，企业数据那边呢？", base_time + timedelta(minutes=8)),
            (lihua.id, "企业数据量比较大，预计明天可以完成全部清洗工作", base_time + timedelta(minutes=12)),
            (admin.id, "好的，辛苦你了，有问题随时沟通", base_time + timedelta(minutes=15)),
            (lihua.id, "收到，谢谢领导关心", base_time + timedelta(minutes=18)),
        ]

        # 单聊消息: lihua <-> wangfang
        msgs_room2 = [
            (lihua.id, "王芳，政务数据接口文档你那边有吗？", base_time - timedelta(hours=1)),
            (wangfang.id, "有的，我发给你", base_time - timedelta(hours=1) + timedelta(minutes=3)),
            (wangfang.id, "接口文档已经上传到共享目录了，你可以去下载", base_time - timedelta(hours=1) + timedelta(minutes=5)),
            (lihua.id, "好的，收到了，谢谢！", base_time - timedelta(hours=1) + timedelta(minutes=8)),
            (wangfang.id, "不客气，有问题随时问我", base_time - timedelta(hours=1) + timedelta(minutes=10)),
        ]

        # 单聊消息: zhaoqiang <-> chenmin
        msgs_room3 = [
            (zhaoqiang.id, "陈敏，新的数据模型设计好了吗？", base_time - timedelta(hours=3)),
            (chenmin.id, "基本框架已经搭好了，还在优化性能", base_time - timedelta(hours=3) + timedelta(minutes=10)),
            (zhaoqiang.id, "大概什么时候能完成？", base_time - timedelta(hours=3) + timedelta(minutes=15)),
            (chenmin.id, "预计今天下午可以提交初版", base_time - timedelta(hours=3) + timedelta(minutes=20)),
            (zhaoqiang.id, "好的，完成后发给我review一下", base_time - timedelta(hours=3) + timedelta(minutes=25)),
        ]

        # 群聊消息: 数据交流大群
        msgs_group1 = [
            (admin.id, "大家好，本周数据采集任务已经全部完成，总数据量突破280万条", base_time - timedelta(hours=5)),
            (lihua.id, "太棒了！各数据源的情况怎么样？", base_time - timedelta(hours=5) + timedelta(minutes=5)),
            (admin.id, "政务数据85万条，互联网采集62万条，企业数据51万条，IoT传感41万条", base_time - timedelta(hours=5) + timedelta(minutes=8)),
            (wangfang.id, "政务数据这块我们组贡献了不少，最近对接了好几个新的政务开放平台", base_time - timedelta(hours=5) + timedelta(minutes=15)),
            (zhaoqiang.id, "技术这边也在优化采集效率，下周预计能提升30%的采集速度", base_time - timedelta(hours=5) + timedelta(minutes=20)),
            (chenmin.id, "数据清洗的AI模型也升级了，准确率从92%提升到了96%", base_time - timedelta(hours=5) + timedelta(minutes=25)),
            (lihua.id, "效率提升很明显，大家辛苦了！", base_time - timedelta(hours=5) + timedelta(minutes=30)),
            (admin.id, "继续保持，下周我们争取突破300万条数据", base_time - timedelta(hours=5) + timedelta(minutes=35)),
            (wangfang.id, "收到，我们会继续努力", base_time - timedelta(hours=5) + timedelta(minutes=40)),
            (zhaoqiang.id, "技术保障没问题", base_time - timedelta(hours=5) + timedelta(minutes=42)),
        ]

        # 群聊消息: 技术研发组
        msgs_group2 = [
            (zhaoqiang.id, "各位，新的WebSocket实时通信模块已经开发完成", base_time - timedelta(hours=4)),
            (chenmin.id, "太好了，性能测试怎么样？", base_time - timedelta(hours=4) + timedelta(minutes=10)),
            (zhaoqiang.id, "单节点支持5000并发连接，消息延迟在50ms以内", base_time - timedelta(hours=4) + timedelta(minutes=15)),
            (lihua.id, "不错，内容审核模块也集成进去了吗？", base_time - timedelta(hours=4) + timedelta(minutes=20)),
            (zhaoqiang.id, "是的，AI审核已经集成，敏感词会自动屏蔽", base_time - timedelta(hours=4) + timedelta(minutes=25)),
            (chenmin.id, "那我这边开始做前端对接", base_time - timedelta(hours=4) + timedelta(minutes=30)),
            (zhaoqiang.id, "好的，API文档我已经更新了", base_time - timedelta(hours=4) + timedelta(minutes=35)),
        ]

        # 群聊消息: 政务数据组
        msgs_group3 = [
            (wangfang.id, "各位，新的政务数据接口已经对接完成", base_time - timedelta(hours=6)),
            (admin.id, "数据质量怎么样？", base_time - timedelta(hours=6) + timedelta(minutes=10)),
            (wangfang.id, "初步检查合格率在93%左右，还有提升空间", base_time - timedelta(hours=6) + timedelta(minutes=15)),
            (lihua.id, "我可以帮忙做数据清洗，用我们的AI模型应该能提升到96%以上", base_time - timedelta(hours=6) + timedelta(minutes=20)),
            (wangfang.id, "那太好了，我把原始数据发给你", base_time - timedelta(hours=6) + timedelta(minutes=25)),
            (admin.id, "很好，团队协作效率很高", base_time - timedelta(hours=6) + timedelta(minutes=30)),
        ]

        # 批量插入消息
        all_msgs = []
        for sender_id, content, created_at in msgs_room1:
            all_msgs.append(ChatMessage(room_id=room1.id, sender_id=sender_id, content=content, created_at=created_at))
        for sender_id, content, created_at in msgs_room2:
            all_msgs.append(ChatMessage(room_id=room2.id, sender_id=sender_id, content=content, created_at=created_at))
        for sender_id, content, created_at in msgs_room3:
            all_msgs.append(ChatMessage(room_id=room3.id, sender_id=sender_id, content=content, created_at=created_at))
        for sender_id, content, created_at in msgs_group1:
            all_msgs.append(ChatMessage(room_id=group1.id, sender_id=sender_id, content=content, created_at=created_at))
        for sender_id, content, created_at in msgs_group2:
            all_msgs.append(ChatMessage(room_id=group2.id, sender_id=sender_id, content=content, created_at=created_at))
        for sender_id, content, created_at in msgs_group3:
            all_msgs.append(ChatMessage(room_id=group3.id, sender_id=sender_id, content=content, created_at=created_at))

        db.add_all(all_msgs)
        db.commit()

        print(f"聊天测试数据添加完成！")
        print(f"  - 单聊房间: 3个")
        print(f"  - 群聊房间: 3个")
        print(f"  - 聊天消息: {len(all_msgs)}条")
        print(f"\n测试账号:")
        print(f"  admin / admin123 (管理员)")
        print(f"  lihua / test123456")
        print(f"  wangfang / test123456")
        print(f"  zhaoqiang / test123456")
        print(f"  chenmin / test123456")

    except Exception as e:
        db.rollback()
        print(f"添加失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    add_chat_test_data()
