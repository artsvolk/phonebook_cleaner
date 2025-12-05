import csv
import re

# Чтение CSV-адресной книги в список contacts_list
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

# Нормализация ФИО: разделение на lastname, firstname, surname
for contact in contacts_list[1:]:
    full_name = " ".join(contact[:3]).split()
    for i in range(3):
        contact[i] = full_name[i] if i < len(full_name) else ""

# Нормализация телефонов: приведение к формату +7(999)999-99-99 или +7(999)999-99-99 доб.9999
for contact in contacts_list[1:]:
    if contact[5]:  # если поле телефона не пустое
        # Извлечение всех цифр из строки телефона
        digits = re.findall(r'\d+', contact[5])
        phone = ''.join(digits)

        # Приведение к 11-значному формату, начинающемуся с 7
        if phone.startswith('8'):
            phone = '7' + phone[1:]
        elif phone.startswith('7') and len(phone) == 11:
            pass  # уже корректный номер
        elif len(phone) == 10:
            phone = '7' + phone
        else:
            # Обработка нестандартных случаев (например, слишком длинный или короткий номер)
            phone = phone[:11] if len(phone) >= 11 else ('7' + phone.zfill(10))[:11]

        # Форматирование основной части номера
        formatted_phone = f"+7({phone[1:4]}){phone[4:7]}-{phone[7:9]}-{phone[9:11]}"

        # Поиск и добавление добавочного номера (если есть)
        ext_match = re.search(r'(?:доб\.?|ext\.?\s*|доп\.?)\s*(\d+)', contact[5], re.IGNORECASE)
        if ext_match:
            ext_number = ext_match.group(1)
            formatted_phone += f" доб.{ext_number}"

        contact[5] = formatted_phone

# Объединение дублирующихся записей по ключу (lastname, firstname)
contacts_dict = {}
for contact in contacts_list[1:]:
    key = (contact[0], contact[1])  # lastname, firstname
    if key not in contacts_dict:
        contacts_dict[key] = contact[:]
    else:
        # Заполнение пропущенных полей из текущей записи
        for i in range(len(contact)):
            if not contacts_dict[key][i] and contact[i]:
                contacts_dict[key][i] = contact[i]

# Преобразование словаря обратно в список
contacts_list = [contacts_list[0]] + list(contacts_dict.values())

# Запись очищенной адресной книги в CSV-файл
with open("phonebook.csv", "w", encoding="utf-8", newline="") as f:
    datawriter = csv.writer(f, delimiter=",")
    datawriter.writerows(contacts_list)