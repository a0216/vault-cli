'use strict';

const { askPassword } = require('../utils/password');
const { loadData, saveData, isInitialized } = require('../core/vault');

module.exports = async function deleteCmd(name) {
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

  if (!data[name]) {
    console.log(`❌ 未找到 "${name}"`);
    return;
  }

  delete data[name];
  saveData(data, masterPassword);
  console.log(`✅ 已删除 "${name}"`);
};
