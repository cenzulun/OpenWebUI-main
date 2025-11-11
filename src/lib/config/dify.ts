// 默认Dify平台配置
const DEFAULT_DIFY_CONFIG = {
	// Dify平台地址 - 可通过环境变量配置
	BASE_URL: import.meta.env.VITE_DIFY_BASE_URL || 'http://192.168.1.4:30002',

	// 是否启用Dify跳转功能
	ENABLED: import.meta.env.VITE_DIFY_ENABLED !== 'false',

	// 按钮显示文本
	BUTTON_TEXT: import.meta.env.VITE_DIFY_BUTTON_TEXT || 'Dify AI Platform',

	// 是否在用户菜单中显示
	SHOW_IN_USER_MENU: import.meta.env.VITE_DIFY_SHOW_IN_USER_MENU !== 'false',

	// 跳转模式
	// 'direct' - 直接跳转
	// 'popup' - 弹窗登录模式（推荐）
	// 'sso' - 单点登录模式
	REDIRECT_MODE: import.meta.env.VITE_DIFY_REDIRECT_MODE || 'popup',

	// 自动登录超时时间（毫秒）
	AUTO_LOGIN_TIMEOUT: parseInt(import.meta.env.VITE_DIFY_TIMEOUT || '10000'),

	// SSO密钥（用于生成签名，实际使用中应该从服务器获取）
	SSO_SECRET: import.meta.env.VITE_DIFY_SSO_SECRET || 'openwebui-dify-secret-key',

	// 是否启用调试模式
	DEBUG: import.meta.env.VITE_DIFY_DEBUG === 'true',

	// 登录成功后的回调延迟（毫秒）
	SUCCESS_CALLBACK_DELAY: 500
};

// 从localStorage加载用户配置
const loadUserDifyConfig = () => {
	// 检查是否在浏览器环境中
	if (typeof localStorage === 'undefined') {
		return DEFAULT_DIFY_CONFIG;
	}

	try {
		const savedConfig = localStorage.getItem('dify_config');
		if (savedConfig) {
			const userConfig = JSON.parse(savedConfig);
			return { ...DEFAULT_DIFY_CONFIG, ...userConfig };
		}
	} catch (error) {
		console.warn('加载用户Dify配置失败，使用默认配置:', error);
	}
	return DEFAULT_DIFY_CONFIG;
};

// 动态Dify配置 - 初始为默认配置，后续可以更新
let currentDifyConfig = DEFAULT_DIFY_CONFIG;

// 在浏览器环境中加载用户配置
if (typeof window !== 'undefined') {
	// 延迟加载，确保localStorage可用
	setTimeout(() => {
		currentDifyConfig = loadUserDifyConfig();
	}, 0);
}

export const DIFY_CONFIG = new Proxy(DEFAULT_DIFY_CONFIG, {
	get(target, prop) {
		// 优先返回当前配置，如果不存在则返回默认配置
		return currentDifyConfig[prop] ?? target[prop];
	},
	set(target, prop, value) {
		// 更新当前配置
		if (currentDifyConfig) {
			currentDifyConfig[prop] = value;
		}
		return true;
	}
});

// 更新Dify配置的函数
export const updateDifyConfig = (newConfig: Partial<typeof DEFAULT_DIFY_CONFIG>) => {
	currentDifyConfig = { ...currentDifyConfig, ...newConfig };

	// 保存到localStorage
	if (typeof localStorage !== 'undefined') {
		try {
			localStorage.setItem('dify_config', JSON.stringify(currentDifyConfig));
		} catch (error) {
			console.warn('保存Dify配置失败:', error);
		}
	}
};

// 获取Dify登录URL（兼容旧版本）
export const getDifyLoginURL = (userInfo?: any, token?: string): string => {
	const baseUrl = DIFY_CONFIG.BASE_URL;

	if (DIFY_CONFIG.REDIRECT_MODE !== 'direct' && userInfo && token) {
		// 构建SSO登录URL，包含用户信息和token
		const params = new URLSearchParams({
			// 用户基本信息
			email: userInfo.email || '',
			name: userInfo.name || '',
			// Open WebUI的token作为认证凭据
			token: token,
			// 来源平台标识
			source: 'openwebui',
			// 时间戳防止重放攻击
			timestamp: Date.now().toString()
		});

		// 如果有角色信息，也传递过去
		if (userInfo.role) {
			params.append('role', userInfo.role);
		}

		// 用户ID
		if (userInfo.id) {
			params.append('user_id', userInfo.id);
		}

		// 头像URL
		if (userInfo.profile_image_url) {
			params.append('avatar', userInfo.profile_image_url);
		}

		return `${baseUrl}/auth/openwebui-sso?${params.toString()}`;
	}

	// 直接跳转模式
	return `${baseUrl}`;
};

// 检查Dify配置是否有效
export const isDifyConfigValid = (): boolean => {
	if (!DIFY_CONFIG.ENABLED) {
		return false;
	}

	if (!DIFY_CONFIG.BASE_URL) {
		if (DIFY_CONFIG.DEBUG) {
			console.warn('Dify配置无效: BASE_URL未设置');
		}
		return false;
	}

	try {
		new URL(DIFY_CONFIG.BASE_URL);
		return true;
	} catch (error) {
		if (DIFY_CONFIG.DEBUG) {
			console.warn('Dify配置无效: BASE_URL格式不正确', DIFY_CONFIG.BASE_URL);
		}
		return false;
	}
};

// 调试日志函数
export const debugLog = (message: string, data?: any): void => {
	if (DIFY_CONFIG.DEBUG) {
		console.log(`[Dify Debug] ${message}`, data);
	}
};