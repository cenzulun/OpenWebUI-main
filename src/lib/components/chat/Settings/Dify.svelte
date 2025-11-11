<script lang="ts">
	import { onMount, getContext } from 'svelte';
	import { toast } from 'svelte-sonner';
	import { DIFY_CONFIG, updateDifyConfig } from '$lib/config/dify';
	import { isDifyConfigValid } from '$lib/config/dify';

	const i18n = getContext('i18n');

	export let show = false;

	let localConfig = {
		enabled: DIFY_CONFIG.ENABLED,
		baseUrl: DIFY_CONFIG.BASE_URL,
		buttonText: DIFY_CONFIG.BUTTON_TEXT,
		showInUserMenu: DIFY_CONFIG.SHOW_IN_USER_MENU,
		redirectMode: DIFY_CONFIG.REDIRECT_MODE,
		timeout: DIFY_CONFIG.AUTO_LOGIN_TIMEOUT,
		debug: DIFY_CONFIG.DEBUG
	};

	let isConnecting = false;
	let isTestingConnection = false;

	// 保存配置
	const saveConfig = () => {
		try {
			updateDifyConfig(localConfig);
			toast.success('Dify配置已保存');
		} catch (error) {
			toast.error('保存配置失败');
			console.error('保存Dify配置失败:', error);
		}
	};

	// 从localStorage加载配置
	const loadConfig = () => {
		try {
			const saved = localStorage.getItem('dify_config');
			if (saved) {
				const savedConfig = JSON.parse(saved);
				localConfig = { ...localConfig, ...savedConfig };
			}
		} catch (error) {
			console.error('加载Dify配置失败:', error);
		}
	};

	// 测试Dify连接
	const testConnection = async () => {
		if (!localConfig.baseUrl) {
			toast.error('请先设置Dify平台地址');
			return;
		}

		isTestingConnection = true;

		try {
			const response = await fetch(`${localConfig.baseUrl}/health`, {
				method: 'GET',
				headers: {
					'Accept': 'application/json'
				}
			});

			if (response.ok) {
				toast.success('成功连接到Dify平台');
			} else {
				toast.error(`连接失败: ${response.status} ${response.statusText}`);
			}
		} catch (error) {
			toast.error('无法连接到Dify平台，请检查地址和网络');
			console.error('Dify连接测试失败:', error);
		} finally {
			isTestingConnection = false;
		}
	};

	// 打开Dify平台
	const openDifyPlatform = () => {
		if (!localConfig.baseUrl) {
			toast.error('请先设置Dify平台地址');
			return;
		}

		window.open(localConfig.baseUrl, '_blank');
	};

	// 重置配置
	const resetConfig = () => {
		if (confirm('确定要重置Dify配置吗？')) {
			localConfig = {
				enabled: true,
				baseUrl: 'http://192.168.1.4:30002',
				buttonText: 'Dify AI Platform',
				showInUserMenu: true,
				redirectMode: 'popup',
				timeout: 10000,
				debug: false
			};
			localStorage.removeItem('dify_config');
			toast.success('配置已重置');
		}
	};

	onMount(() => {
		loadConfig();
	});

	$: if (show) {
		loadConfig();
	}
</script>

<div class="p-4 space-y-6">
	<div class="flex items-center justify-between">
		<div>
			<h3 class="text-lg font-medium text-gray-900 dark:text-white">Dify平台集成</h3>
			<p class="text-sm text-gray-500 dark:text-gray-400 mt-1">
				配置Dify AI平台的连接和登录设置
			</p>
		</div>
		<div class="flex space-x-2">
			<button
				class="px-3 py-1.5 text-sm bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition disabled:opacity-50"
				on:click={testConnection}
				disabled={isTestingConnection || !localConfig.baseUrl}
			>
				{isTestingConnection ? '测试中...' : '测试连接'}
			</button>
			<button
				class="px-3 py-1.5 text-sm bg-gray-500 text-white rounded-lg hover:bg-gray-600 transition"
				on:click={openDifyPlatform}
				disabled={!localConfig.baseUrl}
			>
				打开平台
			</button>
		</div>
	</div>

	<!-- 基本设置 -->
	<div class="space-y-4">
		<h4 class="text-md font-medium text-gray-800 dark:text-gray-200">基本设置</h4>

		<div class="space-y-3">
			<div class="flex items-center justify-between">
				<label class="text-sm font-medium text-gray-700 dark:text-gray-300">
					启用Dify集成
				</label>
				<label class="relative inline-flex items-center cursor-pointer">
					<input
						type="checkbox"
						bind:checked={localConfig.enabled}
						class="sr-only peer"
					/>
					<div
						class="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 dark:peer-focus:ring-blue-800 rounded-full peer dark:bg-gray-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-gray-600 peer-checked:bg-blue-600"
					></div>
				</label>
			</div>

			<div>
				<label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
					Dify平台地址
				</label>
				<input
					type="url"
					bind:value={localConfig.baseUrl}
					placeholder="http://192.168.1.4:30002"
					class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:bg-gray-700 dark:border-gray-600 dark:text-white"
					class:border-red-500={!localConfig.baseUrl || !localConfig.baseUrl.startsWith('http')}
				/>
				{#if !localConfig.baseUrl || !localConfig.baseUrl.startsWith('http')}
					<p class="mt-1 text-sm text-red-500">请输入有效的URL地址（包含http://或https://）</p>
				{/if}
			</div>

			<div>
				<label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
					按钮显示文本
				</label>
				<input
					type="text"
					bind:value={localConfig.buttonText}
					placeholder="Dify AI Platform"
					class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:bg-gray-700 dark:border-gray-600 dark:text-white"
				/>
			</div>

			<div class="flex items-center justify-between">
				<label class="text-sm font-medium text-gray-700 dark:text-gray-300">
					在用户菜单中显示
				</label>
				<label class="relative inline-flex items-center cursor-pointer">
					<input
						type="checkbox"
						bind:checked={localConfig.showInUserMenu}
						class="sr-only peer"
					/>
					<div
						class="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 dark:peer-focus:ring-blue-800 rounded-full peer dark:bg-gray-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-gray-600 peer-checked:bg-blue-600"
					></div>
				</label>
			</div>
		</div>
	</div>

	<!-- 登录设置 -->
	<div class="space-y-4">
		<h4 class="text-md font-medium text-gray-800 dark:text-gray-200">登录设置</h4>

		<div class="space-y-3">
			<div>
				<label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
					跳转模式
				</label>
				<select
					bind:value={localConfig.redirectMode}
					class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:bg-gray-700 dark:border-gray-600 dark:text-white"
				>
					<option value="popup">弹窗登录模式（推荐）</option>
					<option value="direct">直接跳转</option>
					<option value="sso">单点登录</option>
				</select>
				<p class="mt-1 text-sm text-gray-500 dark:text-gray-400">
					{#if localConfig.redirectMode === 'popup'}
						弹窗模式会在新窗口中完成登录，体验更好
					{:else if localConfig.redirectMode === 'direct'}
						直接在新标签页中打开Dify平台
					{:else}
						单点登录模式会自动传递用户信息
					{/if}
				</p>
			</div>

			<div>
				<label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
					登录超时时间（毫秒）
				</label>
				<input
					type="number"
					bind:value={localConfig.timeout}
					min="5000"
					max="60000"
					step="1000"
					class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent dark:bg-gray-700 dark:border-gray-600 dark:text-white"
				/>
				<p class="mt-1 text-sm text-gray-500 dark:text-gray-400">
					弹窗登录的超时时间，建议10-30秒
				</p>
			</div>
		</div>
	</div>

	<!-- 高级设置 -->
	<div class="space-y-4">
		<h4 class="text-md font-medium text-gray-800 dark:text-gray-200">高级设置</h4>

		<div class="space-y-3">
			<div class="flex items-center justify-between">
				<div>
					<label class="text-sm font-medium text-gray-700 dark:text-gray-300">
						调试模式
					</label>
					<p class="text-xs text-gray-500 dark:text-gray-400 mt-1">
						启用后会在控制台输出详细日志
					</p>
				</div>
				<label class="relative inline-flex items-center cursor-pointer">
					<input
						type="checkbox"
						bind:checked={localConfig.debug}
						class="sr-only peer"
					/>
					<div
						class="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 dark:peer-focus:ring-blue-800 rounded-full peer dark:bg-gray-700 peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all dark:border-gray-600 peer-checked:bg-blue-600"
					></div>
				</label>
			</div>
		</div>
	</div>

	<!-- 配置状态 -->
	<div class="p-4 bg-gray-50 dark:bg-gray-800 rounded-lg">
		<h4 class="text-sm font-medium text-gray-800 dark:text-gray-200 mb-2">配置状态</h4>
		<div class="space-y-1 text-sm">
			<div class="flex items-center justify-between">
				<span class="text-gray-600 dark:text-gray-400">配置有效性:</span>
				<span class="{isDifyConfigValid() ? 'text-green-600' : 'text-red-600'}">
					{isDifyConfigValid() ? '✓ 有效' : '✗ 无效'}
				</span>
			</div>
			<div class="flex items-center justify-between">
				<span class="text-gray-600 dark:text-gray-400">当前状态:</span>
				<span class="{localConfig.enabled ? 'text-green-600' : 'text-gray-500'}">
					{localConfig.enabled ? '已启用' : '已禁用'}
				</span>
			</div>
			<div class="flex items-center justify-between">
				<span class="text-gray-600 dark:text-gray-400">平台地址:</span>
				<span class="text-gray-800 dark:text-gray-200 truncate max-w-[200px]">
					{localConfig.baseUrl || '未设置'}
				</span>
			</div>
		</div>
	</div>

	<!-- 操作按钮 -->
	<div class="flex justify-between pt-4 border-t border-gray-200 dark:border-gray-700">
		<button
			class="px-4 py-2 text-sm text-gray-600 dark:text-gray-400 hover:text-gray-800 dark:hover:text-gray-200 transition"
			on:click={resetConfig}
		>
			重置配置
		</button>
		<button
			class="px-4 py-2 text-sm bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition disabled:opacity-50"
			on:click={saveConfig}
			disabled={!localConfig.baseUrl || !localConfig.baseUrl.startsWith('http')}
		>
			保存配置
		</button>
	</div>
</div>