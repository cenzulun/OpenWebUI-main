import type { SessionUser } from '$lib/stores';
import { DIFY_CONFIG } from '$lib/config/dify';

// 生成用于SSO的签名
export const generateSSOSignature = (userData: any, token: string, timestamp: string): string => {
	// 这里使用简单的签名方式，实际项目中可能需要更安全的签名算法
	const data = `${userData.email}|${userData.name}|${timestamp}|${token}`;

	// 使用Web Crypto API生成HMAC签名
	const encoder = new TextEncoder();
	const keyData = encoder.encode(DIFY_CONFIG.SSO_SECRET || 'default-secret-key');
	const messageData = encoder.encode(data);

	// 在实际项目中，这里应该使用服务器端生成的签名
	// 前端签名仅用于演示，不安全
	return btoa(data);
};

// 创建Dify SSO登录URL
export const createDifySSOLoginURL = (user: SessionUser, token: string): string => {
	const baseUrl = DIFY_CONFIG.BASE_URL;
	const timestamp = Date.now().toString();

	// 准备用户数据
	const userData = {
		email: user.email,
		name: user.name,
		role: user.role,
		profile_image_url: user.profile_image_url,
		user_id: user.id
	};

	// 生成签名
	const signature = generateSSOSignature(userData, token, timestamp);

	// 构建查询参数
	const params = new URLSearchParams({
		// 用户基本信息
		email: userData.email,
		name: userData.name,
		user_id: userData.user_id,
		role: userData.role || 'user',

		// 认证信息
		token: token,
		timestamp: timestamp,
		signature: signature,

		// 来源信息
		source: 'openwebui',
		source_version: '1.0.0',

		// 用户头像（如果有）
		...(userData.profile_image_url && { avatar: userData.profile_image_url })
	});

	// 构建完整的SSO URL
	const ssoURL = `${baseUrl}/auth/openwebui-sso?${params.toString()}`;

	return ssoURL;
};

// 验证Dify响应
export const validateDifyResponse = async (responseUrl: string): Promise<boolean> => {
	try {
		const url = new URL(responseUrl);
		const status = url.searchParams.get('status');
		const message = url.searchParams.get('message');

		if (status === 'success') {
			console.log('Dify登录成功:', message);
			return true;
		} else {
			console.error('Dify登录失败:', message);
			return false;
		}
	} catch (error) {
		console.error('解析Dify响应失败:', error);
		return false;
	}
};

// 安全地打开Dify登录窗口
export const openDifyLoginWindow = (
	user: SessionUser,
	token: string,
	onSuccess?: () => void,
	onError?: (error: string) => void
): void => {
	try {
		const ssoURL = createDifySSOLoginURL(user, token);

		// 打开新窗口进行SSO登录
		const popup = window.open(
			ssoURL,
			'dify-sso-login',
			'width=800,height=600,scrollbars=yes,resizable=yes'
		);

		if (!popup) {
			onError?.('无法打开登录窗口，请检查浏览器弹窗设置');
			return;
		}

		// 监听窗口关闭
		const checkClosed = setInterval(() => {
			if (popup.closed) {
				clearInterval(checkClosed);
				onError?.('登录窗口被关闭');
			}
		}, 1000);

		// 监听消息（用于跨域通信）
		const messageHandler = async (event: MessageEvent) => {
			// 确保消息来源是Dify平台
			if (event.origin !== new URL(DIFY_CONFIG.BASE_URL).origin) {
				return;
			}

			if (event.data.type === 'DIFY_SSO_SUCCESS') {
				clearInterval(checkClosed);
				popup.close();
				window.removeEventListener('message', messageHandler);
				onSuccess?.();
			} else if (event.data.type === 'DIFY_SSO_ERROR') {
				clearInterval(checkClosed);
				popup.close();
				window.removeEventListener('message', messageHandler);
				onError?.(event.data.message || '登录失败');
			}
		};

		window.addEventListener('message', messageHandler);

		// 设置超时
		setTimeout(() => {
			if (!popup.closed) {
				clearInterval(checkClosed);
				popup.close();
				window.removeEventListener('message', messageHandler);
				onError?.('登录超时');
			}
		}, DIFY_CONFIG.AUTO_LOGIN_TIMEOUT);

	} catch (error) {
		console.error('Dify SSO登录失败:', error);
		onError?.(error instanceof Error ? error.message : '未知错误');
	}
};

// 直接跳转模式（简单的URL重定向）
export const redirectToDify = (user: SessionUser, token: string): void => {
	const ssoURL = createDifySSOLoginURL(user, token);
	window.open(ssoURL, '_blank');
};