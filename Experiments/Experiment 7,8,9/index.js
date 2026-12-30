const express = require("express");
const mongoose = require("mongoose");

const app = express();
app.use(express.json());

// 1. Connect to MongoDB
mongoose.connect("mongodb://127.0.0.1:27017/studentDB")
.then(() => console.log("MongoDB Connected Successfully!"))
.catch(err => console.log(err));

// 2. Create Student Schema and Model
const studentSchema = new mongoose.Schema({
    name: String,
    age: Number,
    course: String
});

const Student = mongoose.model("Student", studentSchema, "students");

// 3. Insert 5 students and perform Experiment 8 operations
async function performOperations() {
    try {
        const count = await Student.countDocuments();

        // Insert 5 records only if collection is empty
        if (count === 0) {
            await Student.insertMany([
                { name: "Hardik", age: 19, course: "CSE" },
                { name: "Rahul", age: 22, course: "IT" },
                { name: "Aman", age: 21, course: "CSE" },
                { name: "Priya", age: 20, course: "ECE" },
                { name: "Simran", age: 23, course: "CSE" }
            ]);

            console.log("5 Students Inserted Successfully!");

            // Find students older than 20
            const students = await Student.find({ age: { $gt: 20 } });
            console.log("Students Older Than 20:");
            console.log(students);

            // Update age using $set
            await Student.updateOne(
                { name: "Hardik" },
                { $set: { age: 21 } }
            );
            console.log("Student Age Updated Successfully!");

            // Delete one student
            await Student.deleteOne({ name: "Priya" });
            console.log("Student Deleted Successfully!");

        } else {
            console.log("Existing student dataset found. Skipping sample insertion.");
            const students = await Student.find({ age: { $gt: 20 } });
            console.log("Students Older Than 20:");
            console.log(students);
        }

    } catch (error) {
        console.log(error);
    }
}

// 4. POST - Add a new student
app.post("/students", async (req, res) => {
    try {
        const student = await Student.create(req.body);
        res.status(201).json(student);
    } catch (error) {
        res.status(400).json({ error: error.message });
    }
});

// 5. GET - Retrieve all students
app.get("/students", async (req, res) => {
    try {
        const students = await Student.find();
        res.json(students);
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
});

// 6. PUT - Update student by ID
app.put("/students/:id", async (req, res) => {
    try {
        const student = await Student.findByIdAndUpdate(
            req.params.id,
            { $set: req.body },
            { new: true, runValidators: true }
        );

        if (!student) {
            return res.status(404).json({ message: "Student not found" });
        }

        res.json(student);
    } catch (error) {
        res.status(400).json({ error: error.message });
    }
});

// 7. DELETE - Delete student by ID
app.delete("/students/:id", async (req, res) => {
    try {
        const student = await Student.findByIdAndDelete(req.params.id);

        if (!student) {
            return res.status(404).json({ message: "Student not found" });
        }

        res.json({ message: "Student Deleted Successfully!" });
    } catch (error) {
        res.status(400).json({ error: error.message });
    }
});

// 8. Start server after MongoDB connection
mongoose.connection.once("open", async () => {
    await performOperations();

    app.listen(3000, () => {
        console.log("Server running at http://localhost:3000");
    });
});
