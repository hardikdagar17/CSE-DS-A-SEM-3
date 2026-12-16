// A basic GraphQL API using Express + express-graphql
// Run:  npm install  &&  npm start
// Open: http://localhost:4000/graphql  (GraphiQL playground)

const express = require("express");
const { graphqlHTTP } = require("express-graphql");
const { buildSchema } = require("graphql");

// ---------------------------------------------------------------
// 1. Fake database (an in-memory array, resets when server restarts)
// ---------------------------------------------------------------
let students = [
  { id: "1", name: "Deepak Dhull", branch: "CSE", semester: 3, cgpa: 8.4 },
  { id: "2", name: "Riya Sharma", branch: "CSE-DS", semester: 3, cgpa: 9.1 },
  { id: "3", name: "Aman Verma", branch: "IT", semester: 3, cgpa: 7.6 },
];
let nextId = 4;

// ---------------------------------------------------------------
// 2. Schema: describes the data and the operations allowed
//    type     -> shape of an object
//    Query    -> read data (like GET)
//    Mutation -> change data (like POST / PUT / DELETE)
//    "!"      -> field is required (non-null)
// ---------------------------------------------------------------
const schema = buildSchema(`
  type Student {
    id: ID!
    name: String!
    branch: String!
    semester: Int!
    cgpa: Float
  }

  type Query {
    hello: String
    students: [Student!]!
    student(id: ID!): Student
    studentsByBranch(branch: String!): [Student!]!
  }

  type Mutation {
    addStudent(name: String!, branch: String!, semester: Int!, cgpa: Float): Student!
    updateStudent(id: ID!, name: String, branch: String, semester: Int, cgpa: Float): Student
    deleteStudent(id: ID!): Boolean!
  }
`);

// ---------------------------------------------------------------
// 3. Resolvers: functions that actually fetch / change the data.
//    Each name matches a field in Query or Mutation above.
//    Arguments arrive as the first parameter (an object).
// ---------------------------------------------------------------
const root = {
  // ----- Queries -----
  hello: () => "Hello from GraphQL!",

  students: () => students,

  student: ({ id }) => students.find((s) => s.id === id) || null,

  studentsByBranch: ({ branch }) =>
    students.filter((s) => s.branch.toLowerCase() === branch.toLowerCase()),

  // ----- Mutations -----
  addStudent: ({ name, branch, semester, cgpa }) => {
    const student = { id: String(nextId++), name, branch, semester, cgpa };
    students.push(student);
    return student;
  },

  updateStudent: ({ id, ...changes }) => {
    const student = students.find((s) => s.id === id);
    if (!student) return null;
    // only overwrite the fields that were actually sent
    Object.keys(changes).forEach((key) => {
      if (changes[key] !== undefined) student[key] = changes[key];
    });
    return student;
  },

  deleteStudent: ({ id }) => {
    const before = students.length;
    students = students.filter((s) => s.id !== id);
    return students.length < before;
  },
};

// ---------------------------------------------------------------
// 4. Express server: one single endpoint, /graphql
// ---------------------------------------------------------------
const app = express();

app.use(
  "/graphql",
  graphqlHTTP({
    schema,
    rootValue: root,
    graphiql: true, // browser playground for testing queries
  })
);

const PORT = process.env.PORT || 4000;
app.listen(PORT, () => {
  console.log(`GraphQL API running at http://localhost:${PORT}/graphql`);
});