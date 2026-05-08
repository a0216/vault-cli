'use strict';

/**
 * 获取主密码
 * 优先级：环境变量 VAULT_PASSWORD > 交互输入
 */
async function askPassword(prompt = '请输入主密码: ') {
  // 环境变量模式（适用于脚本/自动化）
  if (process.env.VAULT_PASSWORD) {
    return process.env.VAULT_PASSWORD;
  }

  // 非 TTY 模式 fallback：直接读取一行
  if (!process.stdin.isTTY) {
    const readline = require('readline');
    return new Promise((resolve) => {
      const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
      rl.question(prompt, (answer) => {
        rl.close();
        resolve(answer);
      });
    });
  }

  // TTY 交互模式
  try {
    const { password } = require('@inquirer/password');
    return await password({ message: prompt, mask: '*' });
  } catch {
    // fallback
    const readline = require('readline');
    return new Promise((resolve) => {
      const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
      rl.question(prompt, (answer) => {
        rl.close();
        resolve(answer);
      });
    });
  }
}

module.exports = { askPassword };
