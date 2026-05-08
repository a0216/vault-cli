'use strict';

const { askPassword } = require('../utils/password');
const { loadConfig, saveConfig } = require('../core/vault');

module.exports = async function initCmd() {
  console.log('🔐 safekey — 初始化保险箱');
  console.log('');

  const config = loadConfig();
  if (config) {
    console.log('⚠️  保险箱已初始化，如需重置请手动删除 ~/.safekey-cli/');
    return;
  }

  const masterPassword = await askPassword('请设置主密码（不少于 6 位）: ');
  if (masterPassword.length < 6) {
    console.log('❌ 主密码至少 6 位，初始化取消');
    return;
  }

  const confirmPassword = await askPassword('请再次输入主密码: ');
  if (masterPassword !== confirmPassword) {
    console.log('❌ 两次密码不一致，初始化取消');
    return;
  }

  saveConfig({ version: 1, createdAt: new Date().toISOString() });
  // 写入空数据文件（标记已初始化）
  const { saveData } = require('../core/vault');
  saveData({}, masterPassword);
  console.log('');
  console.log('✅ 保险箱初始化成功！数据存储在 ~/.safekey-cli/');
  console.log('💡 使用 safekey add <name> 添加你的第一条记录');
};
