'use strict';

const clipboardy = require('clipboardy');
const { askPassword } = require('../utils/password');
const { loadData, isInitialized } = require('../core/vault');

module.exports = async function getCmd(name, opts) {
  if (!isInitialized()) {
    console.log('❌ 保险箱未初始化，请先执行 safekey init');
    return;
  }

  if (!name) {
    console.log('用法: vault get <name>');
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

  const entry = data[name];
  if (!entry) {
    console.log(`❌ 未找到 "${name}"`);
    return;
  }

  const shouldCopy = opts.copy !== false;
  if (shouldCopy) {
    try {
      await clipboardy.write(entry.value);
      console.log(`✅ 已复制 "${name}" 到剪贴板`);
      console.log('💡 30 秒后请手动清空剪贴板以确保安全');

      // 30秒后自动清空剪贴板
      setTimeout(() => {
        clipboardy.write('').catch(() => {});
      }, 30_000);
    } catch {
      console.log(`⚠️  剪贴板不可用，直接输出:`);
      console.log(entry.value);
    }
  } else {
    console.log(entry.value);
  }
};
