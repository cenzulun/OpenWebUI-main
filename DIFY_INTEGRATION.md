# Open WebUI Dify平台集成

本功能允许用户从Open WebUI直接跳转到Dify AI平台，并支持自动登录。

## 功能特性

- 🔗 **一键跳转**: 在用户菜单中添加Dify平台按钮
- 🔐 **自动登录**: 支持通过JWT token自动登录Dify平台
- ⚙️ **灵活配置**: 支持多种配置选项和自定义设置
- 🎨 **UI集成**: 完美融入Open WebUI的用户界面
- 🛠️ **调试支持**: 内置调试模式和连接测试功能

## 安装和配置

### 1. 环境变量配置

创建 `.env.local` 文件并配置以下环境变量：

```bash
# Dify平台地址
VITE_DIFY_BASE_URL=http://192.168.1.4:30002

# 是否启用Dify集成
VITE_DIFY_ENABLED=true

# 按钮显示文本
VITE_DIFY_BUTTON_TEXT=Dify AI Platform

# 是否在用户菜单中显示
VITE_DIFY_SHOW_IN_USER_MENU=true

# 跳转模式
# popup: 弹窗登录模式（推荐）
# direct: 直接跳转
# sso: 单点登录模式
VITE_DIFY_REDIRECT_MODE=popup

# 登录超时时间（毫秒）
VITE_DIFY_TIMEOUT=10000

# SSO密钥（应与Dify平台配置一致）
VITE_DIFY_SSO_SECRET=your-secret-key

# 调试模式
VITE_DIFY_DEBUG=false
```

### 2. Dify平台配置

为了实现自动登录功能，需要在Dify平台端配置相应的SSO端点：

#### 端点配置

```
URL: /auth/openwebui-sso
方法: GET
```

#### 接收参数

Dify平台需要接收以下参数：

- `email`: 用户邮箱
- `name`: 用户姓名
- `user_id`: 用户ID
- `role`: 用户角色
- `token`: Open WebUI的JWT token
- `timestamp`: 时间戳
- `signature`: 签名（可选，用于验证）
- `source`: 来源标识（固定为 "openwebui"）
- `avatar`: 用户头像URL（可选）

#### 验证逻辑（推荐）

Dify平台可以通过以下方式验证请求的有效性：

1. **验证时间戳**: 确保请求在合理的时间范围内（如5分钟内）
2. **验证签名**: 使用共享密钥验证签名
3. **验证Token**: 验证Open WebUI的JWT token有效性

### 3. 登录流程

#### 弹窗登录模式（推荐）

1. 用户点击Dify按钮
2. 打开新窗口跳转到Dify SSO端点
3. Dify验证用户信息并创建会话
4. 登录成功后关闭窗口
5. Open WebUI收到成功通知

#### 直接跳转模式

1. 用户点击Dify按钮
2. 在新标签页中直接打开Dify平台
3. 用户需要手动登录（如果未登录）

## 用户界面

### 用户菜单按钮

在用户下拉菜单中会显示Dify按钮：

- ✅ **正常状态**: 显示Dify图标和配置的文本
- ⏳ **加载状态**: 显示旋转动画和"Connecting..."文本
- ❌ **禁用状态**: 按钮变灰且不可点击（配置无效时）

### 设置页面

在设置面板中新增了"Dify Integration"标签页，包含以下配置：

#### 基本设置
- 启用/禁用Dify集成
- Dify平台地址
- 按钮显示文本
- 在用户菜单中显示开关

#### 登录设置
- 跳转模式选择
- 登录超时时间设置

#### 高级设置
- 调试模式开关
- 配置状态显示

#### 操作功能
- 测试连接按钮
- 打开平台按钮
- 保存配置按钮
- 重置配置按钮

## 技术实现

### 文件结构

```
src/
├── lib/
│   ├── components/
│   │   ├── icons/
│   │   │   └── Dify.svelte          # Dify图标组件
│   │   └── layout/Sidebar/
│   │       └── UserMenu.svelte      # 用户菜单（已修改）
│   ├── chat/Settings/
│   │   └── Dify.svelte              # Dify设置组件
│   ├── config/
│   │   └── dify.ts                 # Dify配置文件
│   └── utils/
│       └── dify-sso.ts             # SSO登录工具
├── routes/
│   └── (app)/+layout.svelte         # 主布局（无需修改）
└── components/chat/
    └── SettingsModal.svelte         # 设置模态框（已修改）
```

### 核心功能

#### 1. 配置管理

```typescript
// src/lib/config/dify.ts
export const DIFY_CONFIG = {
    BASE_URL: 'http://192.168.1.4:30002',
    ENABLED: true,
    BUTTON_TEXT: 'Dify AI Platform',
    // ...其他配置
};
```

#### 2. SSO登录

```typescript
// src/lib/utils/dify-sso.ts
export const createDifySSOLoginURL = (user: SessionUser, token: string): string => {
    // 构建SSO URL
    const params = new URLSearchParams({
        email: user.email,
        name: user.name,
        token: token,
        // ...其他参数
    });

    return `${DIFY_CONFIG.BASE_URL}/auth/openwebui-sso?${params.toString()}`;
};
```

#### 3. 状态管理

- 使用localStorage存储用户配置
- 响应式更新配置
- 错误处理和重试机制

## 故障排除

### 常见问题

#### 1. Dify按钮不显示

**可能原因**:
- 配置未启用（`VITE_DIFY_ENABLED=false`）
- Dify平台地址无效
- 未在用户菜单中启用显示

**解决方案**:
1. 检查环境变量配置
2. 在设置页面中验证配置有效性
3. 确保"在用户菜单中显示"选项已开启

#### 2. 登录失败

**可能原因**:
- 网络连接问题
- Dify平台SSO端点未配置
- 用户信息不完整

**解决方案**:
1. 测试Dify平台连接
2. 检查Dify平台SSO配置
3. 启用调试模式查看详细日志

#### 3. 配置不生效

**可能原因**:
- 浏览器缓存问题
- localStorage中的配置损坏

**解决方案**:
1. 清除浏览器缓存
2. 在设置页面中重置配置
3. 检查控制台错误信息

### 调试模式

启用调试模式可以在浏览器控制台查看详细的日志信息：

```typescript
// 在设置中启用调试模式，或设置环境变量
VITE_DIFY_DEBUG=true
```

调试日志示例：
```
[Dify Debug] 生成Dify登录URL { url: "...", user: {...} }
[Dify Debug] Dify登录成功
[Dify Debug] 配置有效性检查通过
```

## 安全考虑

### 1. Token安全

- JWT token通过URL参数传递，建议使用HTTPS
- 设置合理的token过期时间
- 在Dify平台端验证token有效性

### 2. 签名验证

虽然示例中实现了签名功能，但前端签名不安全。在生产环境中建议：

- 在服务器端生成签名
- 使用更安全的签名算法（如HMAC-SHA256）
- 定期轮换密钥

### 3. 时间戳验证

- 验证请求的时间戳，防止重放攻击
- 设置合理的有效期（如5分钟）

## 更新和维护

### 版本更新

当更新Open WebUI版本时，Dify集成功能会自动保持兼容，因为：

- 使用标准化的组件结构
- 配置通过localStorage存储，不依赖版本
- 向后兼容的API设计

### 功能扩展

可以考虑的功能扩展：

1. **多平台支持**: 支持跳转到其他AI平台
2. **更多登录方式**: 支持OAuth、LDAP等认证方式
3. **用户同步**: 双向同步用户信息和偏好设置
4. **API集成**: 通过API调用获取Dify平台信息

## 支持和反馈

如果遇到问题或有功能建议，请：

1. 查看控制台日志（启用调试模式）
2. 检查GitHub Issues
3. 提交新的Issue或Pull Request

---

**注意**: 此功能需要Dify平台支持相应的SSO端点才能实现自动登录。如果Dify平台未配置相应端点，仍可通过直接跳转的方式访问平台。