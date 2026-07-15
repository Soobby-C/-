import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from core.database import SessionLocal
from models.user import User
from models.chat import ChatRoom, ChatRoomMember, ChatMessage, RoomType, MemberRole
from core.security import get_password_hash
from datetime import datetime, timedelta

def add_xiaochu_data():
    db = SessionLocal()
    try:
        # 1. 创建小初用户
        xiaochu = db.query(User).filter(User.username == "xiaochu").first()
        if not xiaochu:
            xiaochu = User(
                name="小初",
                username="xiaochu",
                hashed_password=get_password_hash("123456"),
                role="user"
            )
            db.add(xiaochu)
            db.commit()
            db.refresh(xiaochu)
            print("已创建用户: 小初 / 123456")
        else:
            print("用户 小初 已存在")

        # 获取其他用户
        admin = db.query(User).filter(User.username == "admin").first()
        lihua = db.query(User).filter(User.username == "lihua").first()
        wangfang = db.query(User).filter(User.username == "wangfang").first()
        zhaoqiang = db.query(User).filter(User.username == "zhaoqiang").first()
        chenmin = db.query(User).filter(User.username == "chenmin").first()

        base_time = datetime.now() - timedelta(hours=1)

        # ============ 单聊: 小初 <-> 李华 ============
        room1 = ChatRoom(name=None, room_type=RoomType.private, created_by=xiaochu.id)
        db.add(room1)
        db.commit()
        db.refresh(room1)
        db.add_all([
            ChatRoomMember(room_id=room1.id, user_id=xiaochu.id, role=MemberRole.member),
            ChatRoomMember(room_id=room1.id, user_id=lihua.id, role=MemberRole.member),
        ])
        db.commit()

        msgs1 = [
            (xiaochu.id, "李华哥，你好！我是新来的小初，请多关照", base_time - timedelta(minutes=30)),
            (lihua.id, "欢迎欢迎！有什么不懂的随时问我", base_time - timedelta(minutes=28)),
            (xiaochu.id, "谢谢！我想了解一下我们系统的数据采集流程", base_time - timedelta(minutes=25)),
            (lihua.id, "我们主要通过爬虫采集政务公开网、企业API和社交媒体数据，然后经过AI清洗后入库", base_time - timedelta(minutes=22)),
            (xiaochu.id, "明白了，那数据清洗的合格率大概是多少？", base_time - timedelta(minutes=18)),
            (lihua.id, "目前整体合格率在96%左右，AI模型还在持续优化中", base_time - timedelta(minutes=15)),
            (xiaochu.id, "好的，我尽快熟悉起来，争取早日上手", base_time - timedelta(minutes=10)),
            (lihua.id, "加油，有问题随时找我", base_time - timedelta(minutes=8)),
        ]

        # ============ 单聊: 小初 <-> 王芳 ============
        room2 = ChatRoom(name=None, room_type=RoomType.private, created_by=xiaochu.id)
        db.add(room2)
        db.commit()
        db.refresh(room2)
        db.add_all([
            ChatRoomMember(room_id=room2.id, user_id=xiaochu.id, role=MemberRole.member),
            ChatRoomMember(room_id=room2.id, user_id=wangfang.id, role=MemberRole.member),
        ])
        db.commit()

        msgs2 = [
            (xiaochu.id, "王芳姐，听说你负责政务数据这块，能给我介绍一下吗？", base_time - timedelta(minutes=45)),
            (wangfang.id, "当然可以，我们主要对接各省市的政务开放平台，采集公开数据", base_time - timedelta(minutes=42)),
            (xiaochu.id, "目前对接了多少个平台？", base_time - timedelta(minutes=38)),
            (wangfang.id, "已经对接了12个省级平台和35个市级平台，数据量超过85万条", base_time - timedelta(minutes=35)),
            (xiaochu.id, "太厉害了，我也想参与政务数据的工作", base_time - timedelta(minutes=30)),
            (wangfang.id, "欢迎加入，下周我们有个新的省级平台要对接，你可以一起来", base_time - timedelta(minutes=25)),
            (xiaochu.id, "太好了，我一定好好准备", base_time - timedelta(minutes=20)),
        ]

        # ============ 单聊: 小初 <-> 赵强 ============
        room3 = ChatRoom(name=None, room_type=RoomType.private, created_by=xiaochu.id)
        db.add(room3)
        db.commit()
        db.refresh(room3)
        db.add_all([
            ChatRoomMember(room_id=room3.id, user_id=xiaochu.id, role=MemberRole.member),
            ChatRoomMember(room_id=room3.id, user_id=zhaoqiang.id, role=MemberRole.member),
        ])
        db.commit()

        msgs3 = [
            (xiaochu.id, "赵强哥，我想学习一下WebSocket实时通信技术", base_time - timedelta(minutes=60)),
            (zhaoqiang.id, "好啊，我们系统刚实现了WebSocket聊天功能，你可以看看代码", base_time - timedelta(minutes=55)),
            (xiaochu.id, "好的，请问主要用了哪些技术栈？", base_time - timedelta(minutes=50)),
            (zhaoqiang.id, "后端用FastAPI的WebSocket，前端用原生WebSocket API，消息通过JSON格式传输", base_time - timedelta(minutes=45)),
            (xiaochu.id, "明白了，那消息的实时推送是怎么实现的？", base_time - timedelta(minutes=40)),
            (zhaoqiang.id, "每个用户建立连接后加入对应的房间，发送消息时通过ConnectionManager推送给房间内所有在线用户", base_time - timedelta(minutes=35)),
            (xiaochu.id, "懂了，谢谢赵强哥！", base_time - timedelta(minutes=30)),
            (zhaoqiang.id, "不客气，有问题随时问", base_time - timedelta(minutes=28)),
        ]

        # ============ 群聊: 小初加入数据交流大群 ============
        group1 = db.query(ChatRoom).filter(ChatRoom.name == "数据交流大群").first()
        if group1:
            existing = db.query(ChatRoomMember).filter(
                ChatRoomMember.room_id == group1.id,
                ChatRoomMember.user_id == xiaochu.id
            ).first()
            if not existing:
                db.add(ChatRoomMember(room_id=group1.id, user_id=xiaochu.id, role=MemberRole.member))
                db.commit()

            group_msgs1 = [
                (xiaochu.id, "大家好，我是新加入的小初，很高兴认识大家！", base_time - timedelta(minutes=20)),
                (admin.id, "欢迎小初加入团队！", base_time - timedelta(minutes=18)),
                (lihua.id, "欢迎欢迎！", base_time - timedelta(minutes=17)),
                (wangfang.id, "欢迎新同事！", base_time - timedelta(minutes=16)),
                (xiaochu.id, "谢谢大家！我会努力工作的", base_time - timedelta(minutes=14)),
                (zhaoqiang.id, "加油，有问题随时问我们", base_time - timedelta(minutes=12)),
                (chenmin.id, "欢迎小初！", base_time - timedelta(minutes=10)),
            ]
            for sender_id, content, created_at in group_msgs1:
                db.add(ChatMessage(room_id=group1.id, sender_id=sender_id, content=content, created_at=created_at))

        # ============ 群聊: 创建"新人交流群" ============
        new_group = ChatRoom(
            name="新人交流群",
            room_type=RoomType.group,
            description="新成员入职交流、学习讨论",
            created_by=xiaochu.id
        )
        db.add(new_group)
        db.commit()
        db.refresh(new_group)

        db.add_all([
            ChatRoomMember(room_id=new_group.id, user_id=xiaochu.id, role=MemberRole.owner),
            ChatRoomMember(room_id=new_group.id, user_id=lihua.id, role=MemberRole.member),
            ChatRoomMember(room_id=new_group.id, user_id=wangfang.id, role=MemberRole.member),
        ])
        db.commit()

        new_group_msgs = [
            (xiaochu.id, "我建了这个群，方便新人和老员工交流", base_time - timedelta(minutes=5)),
            (lihua.id, "好主意！有什么工作相关的问题都可以在这里问", base_time - timedelta(minutes=3)),
            (wangfang.id, "支持，我也会经常来看看", base_time - timedelta(minutes=2)),
            (xiaochu.id, "谢谢两位前辈，我会好好学习的", base_time - timedelta(minutes=1)),
        ]
        for sender_id, content, created_at in new_group_msgs:
            db.add(ChatMessage(room_id=new_group.id, sender_id=sender_id, content=content, created_at=created_at))

        db.commit()

        total_msgs = len(msgs1) + len(msgs2) + len(msgs3) + len(group_msgs1) + len(new_group_msgs)
        print(f"\n小初的社交沟通案例添加完成！")
        print(f"  - 单聊房间: 3个（李华、王芳、赵强）")
        print(f"  - 群聊房间: 2个（数据交流大群、新人交流群）")
        print(f"  - 聊天消息: {total_msgs}条")
        print(f"\n小初账号: xiaochu / 123456")

    except Exception as e:
        db.rollback()
        print(f"添加失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    add_xiaochu_data()
