class SlotNode:
    def __init__(self, slotId, start, end):
        self.slotId = slotId
        self.start = start
        self.end = end
        self.status = "FREE"
        self.next = None


class DoctorSchedule:
    def __init__(self):
        self.head = None

    def addSlot(self, slotId, start, end):
        newNode = SlotNode(slotId, start, end)
        if self.head is None:
            self.head = newNode
        else:
            temp = self.head
            while temp.next:
                temp = temp.next
            temp.next = newNode

    def cancelSlot(self, slotId):
        temp = self.head
        while temp:
            if temp.slotId == slotId:
                temp.status = "CANCELLED"
                return True
            temp = temp.next
        return False

    def bookSlot(self, slotId):
        temp = self.head
        while temp:
            if temp.slotId == slotId and temp.status == "FREE":
                temp.status = "BOOKED"
                return True
            temp = temp.next
        return False

    def getNextFreeSlot(self):
        temp = self.head
        while temp:
            if temp.status == "FREE":
                return temp
            temp = temp.next
        return None

class CircularQueue:
    def __init__(self, size):
        self.size = size
        self.q = [None] * size
        self.front = self.rear = -1

    def isFull(self):
        return (self.rear + 1) % self.size == self.front

    def isEmpty(self):
        return self.front == -1

    # small change: no print, clean return
    def enqueue(self, token):
        if self.isFull():
            return False  
        if self.isEmpty():
            self.front = 0
        self.rear = (self.rear + 1) % self.size
        self.q[self.rear] = token
        return True

    # small change: no print
    def dequeue(self):
        if self.isEmpty():
            return None
        token = self.q[self.front]
        if self.front == self.rear:
            self.front = self.rear = -1
        else:
            self.front = (self.front + 1) % self.size
        return token

    def peek(self):
        return None if self.isEmpty() else self.q[self.front]

    # small add: check current number of elements
    def currentSize(self):
        if self.isEmpty():
            return 0
        return (self.rear - self.front + self.size) % self.size + 1
import heapq

class Triage:
    def __init__(self):
        self.heap = []

    def insert(self, patientId, severity):
        heapq.heappush(self.heap, (severity, patientId))

    def pop(self):
        if not self.heap:
            return None
        return heapq.heappop(self.heap)
class Patient:
    def __init__(self, pid, name, age, severity=0):
        self.id = pid
        self.name = name
        self.age = age
        self.severity = severity

class PatientIndex:
    def __init__(self):
        self.table = {}

    def upsert(self, patient):
        self.table[patient.id] = patient

    def get(self, pid):
        return self.table.get(pid)
class UndoStack:
    def __init__(self):
        self.stack = []

    def push(self, action):
        self.stack.append(action)

    def pop(self):
        if not self.stack:
            return None
        return self.stack.pop()
class HospitalSystem:
    def __init__(self):
        self.patients = PatientIndex()
        self.undo = UndoStack()
        self.triage = Triage()
        self.queue = CircularQueue(10)
        self.doctorSchedules = {}

    def addDoctor(self, doctorId):
        self.doctorSchedules[doctorId] = DoctorSchedule()

    def registerPatient(self, pid, name, age):
        p = Patient(pid, name, age)
        self.patients.upsert(p)
        self.undo.push(("register", pid))
        print("Patient Registered.")

    def bookRoutine(self, pid, doctorId):
        slot = self.doctorSchedules[doctorId].getNextFreeSlot()
        if not slot:
            print("No free slot")
            return

        token = (pid, doctorId, slot.slotId)
        ok = self.queue.enqueue(token)
        if ok:
            slot.status = "BOOKED"
            self.undo.push(("book", token))
            print("Routine Appointment Booked.")

    def serveNext(self):
        # Emergency first
        emergency = self.triage.pop()
        if emergency:
            print("Serving Emergency:", emergency)
            self.undo.push(("serve_emergency", emergency))
            return

        token = self.queue.dequeue()
        if token:
            print("Serving Routine:", token)
            self.undo.push(("serve_routine", token))

    def emergencyIn(self, pid, severity):
        self.triage.insert(pid, severity)
        self.undo.push(("emergency", pid))
        print("Emergency Added.")

    def undoLast(self):
        action = self.undo.pop()
        if not action:
            print("Nothing to undo.")
            return
        print("Undo:", action)        

if __name__ == "__main__":
    hs = HospitalSystem()

    hs.addDoctor(101)
    hs.doctorSchedules[101].addSlot(1, "10:00", "10:10")
    hs.doctorSchedules[101].addSlot(2, "10:10", "10:20")

    hs.registerPatient(1, "Simran", 20)
    hs.bookRoutine(1, 101)

    hs.emergencyIn(5, 1)

    hs.serveNext()
    hs.serveNext()

    hs.undoLast()
    hs.undoLast()
    hs.undoLast()
        