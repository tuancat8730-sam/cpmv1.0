// This file started as a copy of the Django file, but I've added more
// of my own work in here too. 

function is_valid_email(email) {
  // Checks to see if an email is a valid email. 
  // Returns true for valid, and False for invalid
  if (email == "") {
    return true
  }
  else {
    var regex = /^([a-zA-Z0-9_\.\-\+])+\@(([a-zA-Z0-9\-])+\.)+([a-zA-Z0-9]{2,4})+$/;
    return regex.test(email);
  }
}


function validate_email(email) {
  if (is_valid_email(email.val()) == false) {
    email.addClass('required-field');
    email.attr('title', 'This is not a valid email address.');
    $('input[type="submit"]').button({disabled: true});
  }
  else {
    email.removeClass('required-field');
    email.removeAttr('title');
    $('input[type="submit"]').button({disabled: false});
  }
}


function input_required(input) {
  if (input.val() == "") {
    input.addClass('required-field');
    $('input[type="submit"]').button({disabled: true});
  }
  else {
    input.removeClass('required-field');
    $('input[type="submit"]').button({disabled: false});
  }
}





// ============= Django Functions ========================

function confirm_popup(txt, url, url_one, url_two) {
    var r=confirm(txt);
    if (r == true) {
	var win = window.open(url);
	win.focus();
    }
}

function html_unescape(text) {
    // Unescape a string that was escaped using django.utils.html.escape.
    text = text.replace(/&lt;/g, '<');
    text = text.replace(/&gt;/g, '>');
    text = text.replace(/&quot;/g, '"');
    text = text.replace(/&#39;/g, "'");
    text = text.replace(/&amp;/g, '&');
    return text;
}

function windowname_to_id(text) {
    text = text.replace(/__dot__/g, '.');
    text = text.replace(/__dash__/g, '-');
    return text;
}


function showAddPopup(triggeringLink, pWin) {
    var name = triggeringLink.id.replace(/^add_/, '');
    href = triggeringLink.href;
    if (href.indexOf('?') == -1) {
	href += '?_popup=1';
    } else {
	href  += '&_popup=1';
    }
    var win = window.open(href, name, 'height=500,width=800,resizable=yes,scrollbars=yes');
    win.focus();
    return false;
}

function closeAddPopup(win, newID, newRepr) {
    newID = html_unescape(newID);
    newRepr = html_unescape(newRepr);
    var name = windowname_to_id(win.name);
    var elem = document.getElementById(name);
    if (elem) {
	var o = new Option(newRepr, newID);
	elem.options[elem.options.length] = o;
	o.selected = true;
    } else {
    	var toId = name + "_to";
    	elem = document.getElementById(toId);
    	var o = new Option(newRepr, newID);
    	SelectBox.add_to_cache(toId, o);
    	SelectBox.redisplay(toId);
    }
    win.close();
}


$(function() {

	var c = "";
	$('tr.hh').hover(function() {
		c = $(this).attr('class');
		$(this).removeClass();
		$(this).addClass('tr_hh');
	    },
	    function() {
		$(this).removeClass();
		$(this).addClass(c);
	    });
       
    });
