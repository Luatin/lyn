INSERT INTO public.qr_domain_rules
(category, match_type, pattern, display_name, risk_weight, enabled, priority, notes)
VALUES
('official', 'suffix', 'gov.cn', '政府网站', 0.0, TRUE, 10, '中国政府体系'),
('official', 'suffix', 'court.gov.cn', '法院网站', 0.0, TRUE, 20, '法院系统'),
('official', 'contains', 'police.', '公安网站', 0.0, TRUE, 30, '公安相关'),
('official', 'contains', 'ga.', '公安网站', 0.0, TRUE, 40, '公安相关'),

('platform', 'suffix', 'qq.com', 'QQ/腾讯网站', 0.0, TRUE, 100, '腾讯'),
('platform', 'suffix', 'wechat.com', '微信网站', 0.0, TRUE, 110, '微信'),
('platform', 'suffix', 'weixin.qq.com', '微信网站', 0.0, TRUE, 120, '微信'),
('platform', 'suffix', 'alipay.com', '支付宝网站', 0.0, TRUE, 130, '支付宝'),
('platform', 'suffix', 'taobao.com', '淘宝网站', 0.0, TRUE, 140, '淘宝'),
('platform', 'suffix', 'tmall.com', '天猫网站', 0.0, TRUE, 150, '天猫'),

('shortener', 'contains', 'url.cn', '短链跳转网站', 0.1, TRUE, 200, '短链'),
('shortener', 'contains', 't.cn', '短链跳转网站', 0.1, TRUE, 210, '短链'),
('shortener', 'contains', 'dwz', '短链跳转网站', 0.1, TRUE, 220, '短链'),
('shortener', 'contains', 'bit.ly', '短链跳转网站', 0.1, TRUE, 230, '短链')
ON CONFLICT (category, match_type, pattern) DO NOTHING;
