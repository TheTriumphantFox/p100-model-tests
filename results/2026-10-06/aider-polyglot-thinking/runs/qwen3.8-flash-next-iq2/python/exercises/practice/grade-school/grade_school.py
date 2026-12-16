class School:
    def __init__(self):
        self._grades = {}
        self._students = set()
        self._added = []

    def add_student(self, name, grade):
        if name in self._students:
            self._added.append(False)
            return False
        self._students.add(name)
        if grade not in self._grades:
            self._grades[grade] = []
        self._grades[grade].append(name)
        self._grades[grade].sort()
        self._added.append(True)
        return True

    def roster(self):
        result = []
        for grade in sorted(self._grades.keys()):
            result.extend(self._grades[grade])
        return result

    def grade(self, grade_number):
        return list(self._grades.get(grade_number, []))

    def added(self):
        return self._added
