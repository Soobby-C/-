"""初始化RBAC权限数据"""
from core.database import SessionLocal
from models.rbac import RbacRole, RbacPermission
from core.security import get_password_hash
from models.user import User


def init_rbac():
    db = SessionLocal()
    try:
        # 检查是否已初始化
        if db.query(RbacPermission).count() > 0:
            print("RBAC数据已存在，跳过初始化")
            return

        # ===== 创建权限 =====
        permissions_data = [
            # 用户管理
            {"name": "查看用户列表", "code": "user:list", "menu": "用户管理",
             "description": "可以查看系统中的用户列表和详细信息"},
            {"name": "创建用户", "code": "user:create", "menu": "用户管理",
             "description": "可以创建新的系统用户账号"},
            {"name": "编辑用户", "code": "user:edit", "menu": "用户管理",
             "description": "可以修改用户信息、重置密码、分配角色"},
            {"name": "删除用户", "code": "user:delete", "menu": "用户管理",
             "description": "可以删除系统用户账号"},

            # 角色管理
            {"name": "查看角色列表", "code": "role:list", "menu": "角色管理",
             "description": "可以查看系统中的角色列表和权限配置"},
            {"name": "创建角色", "code": "role:create", "menu": "角色管理",
             "description": "可以创建新的系统角色"},
            {"name": "编辑角色", "code": "role:edit", "menu": "角色管理",
             "description": "可以修改角色信息和权限分配"},
            {"name": "删除角色", "code": "role:delete", "menu": "角色管理",
             "description": "可以删除非系统内置角色"},

            # 权限管理
            {"name": "查看权限列表", "code": "permission:list", "menu": "权限管理",
             "description": "可以查看系统中所有权限及其说明"},
            {"name": "创建权限", "code": "permission:create", "menu": "权限管理",
             "description": "可以创建新的权限项"},
            {"name": "编辑权限", "code": "permission:edit", "menu": "权限管理",
             "description": "可以修改权限名称和描述"},
            {"name": "删除权限", "code": "permission:delete", "menu": "权限管理",
             "description": "可以删除不再使用的权限项"},

            # 数据源管理
            {"name": "查看数据源", "code": "datasource:list", "menu": "数据源管理",
             "description": "可以查看数据源列表和配置信息"},
            {"name": "管理数据源", "code": "datasource:manage", "menu": "数据源管理",
             "description": "可以创建、编辑、删除数据源连接"},

            # 任务管理
            {"name": "查看任务", "code": "task:list", "menu": "任务管理",
             "description": "可以查看任务列表和执行状态"},
            {"name": "管理任务", "code": "task:manage", "menu": "任务管理",
             "description": "可以创建、编辑、删除任务"},

            # AI清洗
            {"name": "使用AI清洗", "code": "cleaning:use", "menu": "AI清洗",
             "description": "可以使用AI数据清洗功能"},
            {"name": "管理清洗规则", "code": "cleaning:manage", "menu": "AI清洗",
             "description": "可以创建和管理清洗规则模板"},

            # 数据仓库
            {"name": "查看数据仓库", "code": "warehouse:list", "menu": "数据仓库",
             "description": "可以浏览数据仓库中的数据表"},
            {"name": "管理数据仓库", "code": "warehouse:manage", "menu": "数据仓库",
             "description": "可以导入、导出、删除数据"},

            # 智能问数
            {"name": "使用智能问数", "code": "qa:use", "menu": "智能问数",
             "description": "可以使用自然语言查询数据"},
            {"name": "管理知识库", "code": "qa:manage", "menu": "智能问数",
             "description": "可以管理智能问数的知识库配置"},

            # 数字员工
            {"name": "查看数字员工", "code": "agent:list", "menu": "数字员工",
             "description": "可以查看数字员工列表"},
            {"name": "管理数字员工", "code": "agent:manage", "menu": "数字员工",
             "description": "可以创建、配置、启停数字员工"},

            # 内容审核
            {"name": "查看审核列表", "code": "moderation:list", "menu": "内容审核",
             "description": "可以查看待审核和已审核的内容列表"},
            {"name": "执行审核操作", "code": "moderation:review", "menu": "内容审核",
             "description": "可以对内容进行通过、拒绝等审核操作"},
            {"name": "管理审核规则", "code": "moderation:manage", "menu": "内容审核",
             "description": "可以配置内容审核的规则和策略"},

            # 可视化大屏
            {"name": "查看大屏", "code": "screen:view", "menu": "可视化大屏",
             "description": "可以查看数据可视化大屏"},
            {"name": "管理大屏", "code": "screen:manage", "menu": "可视化大屏",
             "description": "可以编辑和配置可视化大屏布局"},
        ]

        for p in permissions_data:
            perm = RbacPermission(**p)
            db.add(perm)
        db.commit()
        print(f"创建了 {len(permissions_data)} 个权限")

        # ===== 创建角色 =====
        all_perms = db.query(RbacPermission).all()

        # 超级管理员 - 所有权限
        admin_role = RbacRole(
            name="超级管理员", code="super_admin",
            description="拥有系统全部权限，可管理所有模块和用户",
            level=4, is_system=True
        )
        admin_role.permissions = all_perms
        db.add(admin_role)

        # 数据分析师 - 数据相关权限
        analyst_perms = db.query(RbacPermission).filter(
            RbacPermission.code.in_([
                "user:list", "datasource:list", "task:list", "task:manage",
                "cleaning:use", "warehouse:list", "qa:use", "screen:view"
            ])
        ).all()
        analyst_role = RbacRole(
            name="数据分析师", code="analyst",
            description="可访问数据仓库和智能问数功能，进行数据分析",
            level=2, is_system=True
        )
        analyst_role.permissions = analyst_perms
        db.add(analyst_role)

        # 普通用户 - 基础查询权限
        user_perms = db.query(RbacPermission).filter(
            RbacPermission.code.in_(["qa:use", "screen:view"])
        ).all()
        user_role = RbacRole(
            name="普通用户", code="normal_user",
            description="基础查询权限，仅可使用智能问数和查看大屏",
            level=1, is_system=True
        )
        user_role.permissions = user_perms
        db.add(user_role)

        # 审核员 - 内容审核权限
        mod_perms = db.query(RbacPermission).filter(
            RbacPermission.code.in_([
                "moderation:list", "moderation:review",
                "user:list", "qa:use", "screen:view"
            ])
        ).all()
        mod_role = RbacRole(
            name="审核员", code="moderator",
            description="负责内容审核工作，可查看和审核用户发布的内容",
            level=3, is_system=True
        )
        mod_role.permissions = mod_perms
        db.add(mod_role)

        db.commit()
        print("创建了 4 个系统角色：超级管理员、数据分析师、普通用户、审核员")

        # ===== 给admin用户分配超级管理员角色 =====
        admin_user = db.query(User).filter(User.username == "admin").first()
        if admin_user:
            admin_user.rbac_roles = [admin_role]
            db.commit()
            print("已为admin用户分配超级管理员角色")

    except Exception as e:
        db.rollback()
        print(f"初始化RBAC数据失败: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    init_rbac()
