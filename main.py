from flask import Flask, redirect, url_for, session, request, render_template, abort
from settings import *
from db_scripts import *
from werkzeug.security import check_password_hash, generate_password_hash


app = Flask(__name__)

@app.route('/')
@app.route('/index')
def index():
    user = getUser()
    return render_template('about.html', user=user)

@app.route('/user/edit', methods=['POST', 'GET'])
def userEdit():
    if not 'AUTH' in session:
        abort(403)
    
    user = getUser()
    
    errors = []

    if request.method == 'POST':

        user = request.form.copy()
        
        if request.form['name'] == '':
            errors.append('Поле Ім\'я не може бути порожнім!')

        if request.form['login'] == '':
            errors.append('Поле Логін не може бути порожнім!')
        
        if request.form['description_short'] == '':
            errors.append('Поле Короткий опис не може бути порожнім!')

        if request.form['description'] == '':
            errors.append('Поле Опис не може бути порожнім!')

        # Пароль змінюється лише, якщо користувач ввів новий пароль
        if request.form['password'] != '':
            if request.form['password'] != request.form['password_confirm']:
                errors.append('Пароль і підтвердження паролю не співпадають!')
            elif len(request.form['password']) < 8:
                errors.append('Пароль менше 8 символів!')
            elif request.form['password'].istitle():
                errors.append('Пароль менше 8 символів!')
            else:
                user['password'] = generate_password_hash(user['password'])

        if len(errors) == 0 and request.files['image'].filename != '':
            # print('POPITKA!', request.files['image'])
            image = request.files['image']
            image.save(f"{PATH_UPLOADS}{image.filename}")
            user['image'] = image.filename   

        if len(errors) == 0:
            updateUser(user)
            return redirect(url_for('index'))

    return render_template('userEdit.html', user=user, errors=errors)

@app.route('/auth', methods=['POST', 'GET'])
def auth():
    if 'AUTH' in session:
        return redirect(url_for('index'))
    
    errors = []
    user = getUser()
    if request.method == 'POST':

        if request.form['login'] == '':
            errors.append('Поле Логін не може бути порожнім!')

        if user['login'] != request.form['login']:
            errors.append('Логін не вірний!')

        if request.form['password'] == '':
            errors.append('Поле Пароль не може бути порожнім!')
        else:
            if not check_password_hash(user['password'], request.form['password']):
                errors.append('Пароль невірний!')

        if not errors:
            session['AUTH'] = True
            # session['user'] = user['login']
            # session['image'] = user['image']

            return redirect(url_for('index'))

    return render_template('auth.html', errors = errors)

@app.route('/out')
def out():
    if 'AUTH' in session:
        session.clear()

    return redirect(url_for('auth'))

@app.route('/post/category/<category_name>', methods=['POST', 'GET'])
def postCategory(category_name):
    category_id = getIdByCategory(category_name)
    errors = []

    if request.method == 'POST':

        if request.form['title'] == '':
            errors.append('Заголовок не може бути порожнім!')

        if request.form['post'] == '':
            errors.append('Текст не може бути порожнім!')

        filename = None
        if request.files['image'].filename != '':
            image = request.files['image']
            image.save(f"{PATH_UPLOADS}{image.filename}")
            filename = image.filename   

        if len(errors) == 0:
            addPost(request.form['category_id'], request.form['post'], request.form['title'], filename)

    posts = getPostsByCategory(category_name)

    return render_template('post_category.html', category_name=category_name, posts=posts, category_id=category_id, errors=errors)

@app.route('/post/delete/<post_id>/<category_name>')
def deletePost(post_id, category_name):
    if not 'AUTH' in session:
        abort(403)
    delPost(post_id)
    return redirect(f'/post/category/{category_name}')

@app.route('/post/view')
def postView():
    return '<h1>post View</h1>'

@app.route('/about')
def about():
    return '<h1>About</h1>'

@app.errorhandler(403)
def page_not_found(e):
    return render_template('403.html'), 403
# app.add_url_rule('/', 'index', index)
# app.add_url_rule('/index', 'index', index)

# app.add_url_rule('/post/category', 'postCategory', postCategory)
# app.add_url_rule('/post/view', 'postView', postView)

# app.add_url_rule('/about', 'about')

app.config['SECRET_KEY'] = 'VeryStrongKey'

if __name__ == '__main__':
    app.run(debug=True)