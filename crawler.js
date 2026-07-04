const puppeteer = require('puppeteer');

async function crawl() {
    const browser = await puppeteer.launch({ 
        headless: false,
        slowMo: 50
    });
    
    const page = await browser.newPage();
    
    console.log('رفتن به صفحه لاگین...');
    await page.goto('https://jobvision.ir/users/login', { waitUntil: 'networkidle2' });
    
    console.log('لطفاً لاگین کن و Enter بزن...');
    await new Promise(resolve => process.stdin.once('data', resolve));
    
    console.log('رفتن به صفحه درخواست‌ها...');
    await page.goto('https://jobvision.ir/dashboard/applications', { waitUntil: 'networkidle2' });
    
    console.log('HTML صفحه رو چاپ می‌کنم...');
    const html = await page.content();
    console.log(html.substring(0, 500));
    
    await browser.close();
}

crawl();
