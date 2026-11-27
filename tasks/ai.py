import re
from datetime import date, timedelta
from calendar import monthrange


# Natural-language task creation
def parse_task_text(text, today):

    text = text.strip()

    if not text:
        raise ValueError("Text must not be empty")

    title = text
    description = text
    due_date = None
    recurrence = None

    # Handle tomorrow
    if "tomorrow" in text.lower():
        due_date = today + timedelta(days=1)

    # Handle monthly recurrence
    if "every month" in text.lower():

        recurrence = "monthly"

        match = re.search(
            r'\b(\d{1,2})(st|nd|rd|th)\b',
            text,
            re.IGNORECASE
        )

        if match:
            day = int(match.group(1))

            if not 1 <= day <= 31:
                raise ValueError("Invalid day of month")

            year = today.year
            month = today.month

            while True:

                if day <= monthrange(year, month)[1]:

                    candidate = date(year, month, day)

                    if candidate >= today:
                        due_date = candidate
                        break

                month += 1

                if month == 13:
                    month = 1
                    year += 1

    # Remove unnecessary words from title
    title = re.sub(
        r'^remind me to\s+',
        '',
        title,
        flags=re.IGNORECASE
    )

    title = re.sub(
        r'\bon\s+(the\s+)?\d{1,2}(st|nd|rd|th)'
        r'(\s+of\s+every month)?\b',
        '',
        title,
        flags=re.IGNORECASE
    )

    title = re.sub(
        r'\b(tomorrow|every month)\b',
        '',
        title,
        flags=re.IGNORECASE
    )

    title = title.strip(" ,.!").capitalize()

    result = {
        "title": title,
        "description": description,
        "due_date": due_date.isoformat() if due_date else None
    }

    if recurrence:
        result["recurrence"] = recurrence

    return result


# Automatic task breakdown
def break_down_task(task):

    parts = re.split(
        r'\band\b|,',
        task.description,
        flags=re.IGNORECASE
    )

    subtasks = []

    for part in parts:

        part = part.strip()

        if part:

            subtasks.append({
                "title": part[0].upper() + part[1:],
                "description": part,
                "completed": False,
                "priority": task.priority
            })

    return subtasks