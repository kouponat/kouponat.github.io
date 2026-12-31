s = open('contact.html', encoding='utf-8').read()
i = s.find('contact-grid')
print(s[max(0, i - 120):i + 800])
