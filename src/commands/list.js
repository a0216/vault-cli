'use strict';

const { askPassword } = require('../utils/password');
const { loadData, isInitialized } = require('../core/vault');

module.exports = async function listCmd() {
  if (!isInitialized()) {
    console.log('❌ 保险箱未初始化，请先执行 safekey init');
    return;
  }

  const masterPassword = await askPassword();
  let data;
  try {
    data = loadData(masterPassword);
  } catch (e) {
    console.log('❌ 主密码错误');
    return;
  }

  const keys = Object.keys(data);
  if (keys.length === 0) {
    console.log('📭 保险箱是空的，使用 vault add <name> 添加记录');
    return;
  }

  const maxLen = Math.max(...keys.map(k => k.length), 4);
  console.log('');
  console.log(`  ${'名称'.padEnd(maxLen + 4)} 更新时间`);
  console.log(`  ${'─'.repeat(maxLen + 2)}  ${'─'.repeat(20)}`);
  keys.sort().forEach(k => {
    const entry = data[k];
    const time = entry.updatedAt
      ? new Date(entry.updatedAt).toLocaleString('zh-CN', { hour12: false })
      : '未知';
    console.log(`  ${k.padEnd(maxLen + 4)} ${time}`);
  });
  console.log('');
  console.log(`📦 共 ${keys.length} 条记录`);
};
