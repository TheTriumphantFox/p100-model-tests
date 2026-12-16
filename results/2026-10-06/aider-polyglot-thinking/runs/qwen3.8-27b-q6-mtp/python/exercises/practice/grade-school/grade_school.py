class School:
    def __init__(self):
        self._students = {}
        self._added = []
        self._names = set()

    def add_student(self, name, grade):
        if name in self._names:
            self._added.append(False)
            return False
        if grade not in self._students:
            self._students[grade] = set()
        self._students[grade].add(name)
        self._names.add(name)
        self._added.append(True)
        return True

    def roster(self):
        result = []
        for grade in sorted(self._students.keys()):
            result.extend(sorted(self._students[grade]))
        return result

    def grade(self, grade_number):
        if grade_number in self._students:
            return sorted(self._students[grade_number])
        return []

    def added(self):
        return list(self._added)
