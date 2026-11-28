from flask_wtf import FlaskForm
from wtforms import (
    BooleanField, DateField, HiddenField, IntegerField, PasswordField,
    SelectField, StringField, SubmitField, TextAreaField,
)
from wtforms.validators import Email, EqualTo, InputRequired, Length, Optional, ValidationError


def ascii_only(form, field):
    """E-mail addresses are compared by MySQL with a case- and accent-insensitive
    collation, but 'user@u\u015btclug.org' or 'user@u\u00dftclug.org' are delivered to
    different mail domains than 'user@ustclug.org'.  Only ASCII addresses mean the
    same thing to the database and to the mail system."""
    if field.data and not field.data.isascii():
        raise ValidationError('Only ASCII email addresses are supported.')


EMAIL_VALIDATORS = [InputRequired(), Email(), ascii_only, Length(max=63)]


class OptionalIntegerField(IntegerField):
    def process_formdata(self, valuelist):
        if valuelist:
            if valuelist[0].strip() == '':
                self.data = None
            else:
                try:
                    self.data = int(valuelist[0])
                except (ValueError, TypeError):
                    self.data = None
                    raise ValueError(self.gettext('Not a valid integer value'))


class RegisterForm(FlaskForm):
    email = StringField('USTC Email', EMAIL_VALIDATORS)
    password = PasswordField('Password', [InputRequired(), EqualTo('confirm', message='Passwords must match')])
    confirm = PasswordField('Repeat Password', [InputRequired()])
    submit = SubmitField('Register')


class LoginForm(FlaskForm):
    email = StringField('Email', EMAIL_VALIDATORS)
    password = PasswordField('Password', [InputRequired()])
    submit = SubmitField('Login')


class ApplyForm(FlaskForm):
    name = StringField('Name in native language (e.g. 张三)', [InputRequired()])
    studentno = StringField('Student/Staff No. (e.g. PB18000001)', [InputRequired()])
    phone = StringField('Phone', [InputRequired()])
    reasonClass = SelectField('Qualification', [Optional()], choices=[])
    reasonText = TextAreaField(
        'For asterisk-marked reasons, please provide details below',
        [Optional()],
        render_kw={'placeholder': 'Enter any extra information here'},
    )
    agree = BooleanField(
        'I have read and agree to the Terms of Service and the Constitution',
        id='agreeConstitution',
    )
    submit_btn = SubmitField('Apply')


class ChangePasswordForm(FlaskForm):
    oldpassword = PasswordField('Current Password', [InputRequired()])
    password = PasswordField('New Password', [InputRequired(), EqualTo('confirm', message='Passwords must match')])
    confirm = PasswordField('Repeat Password', [InputRequired()])
    submit = SubmitField('Change Password')


class RecoverPasswordForm(FlaskForm):
    email = StringField('Email', EMAIL_VALIDATORS)
    submit = SubmitField('Recover Password')


class ResetPasswordForm(FlaskForm):
    password = PasswordField('New Password', [InputRequired(), EqualTo('confirm', message='Passwords must match')])
    confirm = PasswordField('Repeat Password', [InputRequired()])
    token = HiddenField('token')
    submit = SubmitField('Submit')


class CreateForm(FlaskForm):
    email = StringField('Email', EMAIL_VALIDATORS)
    password = PasswordField('Password', [InputRequired(), EqualTo('confirm', message='Passwords must match')])
    confirm = PasswordField('Repeat Password', [InputRequired()])
    submit = SubmitField('Register')


class RejectForm(FlaskForm):
    rejectreason = TextAreaField('Reject reason', [InputRequired()])
    expiration = DateField('Expiration date', [Optional()])
    force = BooleanField('Force (cancel existing service immediately)', [Optional()])
    submit = SubmitField('Reject')


class BanForm(FlaskForm):
    banreason = TextAreaField('Ban reason', [InputRequired()])
    submit = SubmitField('Ban')


class MailForm(FlaskForm):
    subject = StringField('Subject', [InputRequired()])
    content = TextAreaField('Content', [InputRequired()])
    submit = SubmitField('Send')


class EditForm(FlaskForm):
    name = StringField('Name')
    studentno = StringField('Student/Staff No.')
    phone = StringField('Phone')
    quota = OptionalIntegerField(
        'Monthly quota (KiB)',
        description='Enter the raw RADIUS value in KiB (e.g. 1048576 for 1 GiB). Leave blank to use the default.',
        filters=[lambda x: x or None],
        render_kw={'placeholder': 'default'},
    )
    submit = SubmitField('Save')
