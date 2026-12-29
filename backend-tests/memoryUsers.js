// Keeps the User model in memory, so tests never write accounts to Atlas.
const User = require('../backend/src/models/User')

const saved = new Map()
const hide = user => { const {password, ...rest} = user.toObject(); return rest }
const query = value => {
  const promise = Promise.resolve(value)
  promise.select = () => Promise.resolve(Array.isArray(value) ? value.map(hide) : value && hide(value))
  return promise
}
User.init = User.createIndexes = async () => {}
User.prototype.save = async function () { await this.validate(); saved.set(String(this._id), this); return this }
User.findOne = ({email}) => query([...saved.values()].find(u => u.email === email.toLowerCase().trim()) || null)
User.findById = id => query(saved.get(String(id)) || null)
User.find = () => query([...saved.values()])
User.findByIdAndUpdate = (id, change) => {
  const user = saved.get(String(id))
  if (!user) return query(null)
  const {$addToSet, $pull, ...fields} = change
  if ($addToSet) user.savedEvents.addToSet($addToSet.savedEvents)
  if ($pull) user.savedEvents.pull($pull.savedEvents)
  const before = user.toObject()
  for (const [k, v] of Object.entries(fields)) if (v !== undefined) user[k] = v
  const check = user.validate()
  const undo = err => { user.set(before); throw err }
  const promise = check.then(() => user, undo)
  promise.select = () => promise.then(hide)
  return promise
}
User.findByIdAndDelete = id => { const user = saved.get(String(id)); saved.delete(String(id)); return query(user || null) }

module.exports = {saved}
