'use strict';

const clipboardy = require('clipboardy');
const { askPassword } = require('../utils/password');
const { loadConfig, loadData, saveData, isInitialized } = require('../core/vault');

module.exports = async function addCmd(name, opts) {
  if (!isInitialized()) {
    console.log('❌ 保险箱未初始化，请先执行 safekey init');
    return;
  }

  const nameStr = name || opts.name;
  if (!nameStr) {
    console.log('用法: vault add <name>  或  vault add -n <name> -v <value>');
    return;
  }

  const masterPassword = await askPassword();
  const config = loadConfig();
  if (!config) {
    console.log('❌ 配置读取失败');
    return;
  }

  let value = opts.value;
  if (!value) {
    value = await askPassword(`请输入 "${nameStr}" 的值: `);
    if (!value) {
      console.log('❌ 值不能为空');
      return;
    }
  }

  let data;
  try {
    data = loadData(masterPassword);
  } catch (e) {
    console.log('❌ 主密码错误');
    return;
  }

  if (data[nameStr]) {
    console.log(`⚠️  "${nameStr}" 已存在，将被覆盖`);
  }

  data[nameStr] = {
    value,
    createdAt: data[nameStr]?.createdAt || new Date().toISOString(),
    updatedAt: new Date().toISOString(),
  };

  saveData(data, masterPassword);
  console.log(`✅ "${nameStr}" 已保存`);
};
