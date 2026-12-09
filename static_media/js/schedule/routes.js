// NOTICE ME
$(document).ready(function(){


  // We build a date based on the URL, then pass it to our WO loader function
  var url = window.location.pathname;
  var date = url.split('/');
  var month = parseInt(date[4]);
  var day = parseInt(date[5]);
  // pad the month if it's below 10
  if (month < 10) {
    month = "0" + month;
  }

  // Pad the day, if below 10
  if (day < 10) {
    day = "0" + day
  }

  date = date[3] + "-" + month + "-" + day;
  update_subd_revenue(date);
  build_wo_list(date);
  build_routes(date);

  $("button.del-route").live('click', function(){
    var id = $(this).attr("id").substring(2);

    // Set the route ID onto the data of the delete_route <div> so that
    // we can send that ID to the server 
    $("#delete_route").data("r_id", id);
    $("#delete_route").dialog("open");
  });

  $(".del_this_wo").live('click', function(){
    console.log('hello')
    var rt_item = $('.rt_item').text();
    var sch_item= $('.sch_item').text();
    var isDone = $('.is_complete').text();
    var elem_id = $('.elem_id').text();
    console.log(rt_item)
    console.log(sch_item)
    console.log(isDone)
    console.log(elem_id)
    if (isDone != true) {
        $("#" + elem_id).remove();
        $.getJSON("/schedule/routes/remove-route-item/", { rt_item: rt_item, sch_item: sch_item }, function(json){
          // Once the item has been removed from the route, only then can we call the "build wo list" function
          build_wo_list(date);
          update_subd_revenue(date);
        });
    }
  });

  $(".wo-event").live('click', function(){
    var rt_item = $(this).data('rt_item');
    var sch_item= $(this).data('sch_item');
    var isDone = $(this).data('isComplete');
    if (isDone != true) {
        $(this).remove();
        $.getJSON("/schedule/routes/remove-route-item/", { rt_item: rt_item, sch_item: sch_item }, function(json){
          // Once the item has been removed from the route, only then can we call the "build wo list" function
          build_wo_list(date);
          update_subd_revenue(date);
        });
    }
  });

  $("#delete_route").dialog({
    autoOpen: false,
    modal: true,
    buttons: {
      "Yes, delete this route": function(){
        $(this).dialog("close");
        var id = $("#delete_route").data("r_id");
        delete_route_function(id, date);
      },
      Cancel: function(){
        $(this).dialog("close");
      }
    }
  });

  // Dialog for creating a new route. This will open when a work order is dragged onto the empty route
  $("#create_route").dialog({
    autoOpen: false,
    height: 175,
    width: 400,
    modal: true,
    buttons: {
      "Create Route": function(){
        $(this).dialog("close");
        var sch_item = $("#select_div").data("sch_item");
        var pos = 0;
        var c = $("#lead_choice option:selected").val();
        create_new_route(c, date, sch_item, pos);
      },
      Cancel: function() {
        $(this).dialog("close");
        var sch_item = $("#select_div").data("sch_item");
        var pos = 0;
        create_new_route(false, date, sch_item, pos);
      }
    }
  });

  $("#pickDay").datepicker({
    onSelect: function (date) {
      var dts = date.split('/')
      window.location="/schedule/routes/" + dts[2] + "/" + dts[0] + "/" + dts[1] + "/"
    }
  });

});

function update_subd_revenue(date) {
  $.getJSON("/schedule/route-subd-revenue/", { date: date}, function(d){
    $.each(d, function(key) {
      var key = key
      $("#rev_"+d[key].route).text("$" + d[key].rev);
      $("#lead_"+d[key].route).text(d[key].lead);
    });
  });
}

function delete_route_function(id, date){
  // Deletes the route and all it's route items
  $.getJSON("/schedule/routes/delete-route/", { id: id }, function(json){
    $("#route_" + id).remove();
    build_wo_list(date);
  });
  update_subd_revenue(date);
}

function add_empty_route() {
  // Next block creates the empty route placeholder.
  // It adds all the jQuery functionality needed to drag
  // work orders into it
  var empty_route = $("<div></div>");
  empty_route.addClass('empty-route');
  empty_route.addClass('grid_3');
  empty_route.attr('id', 'empty_route');

  // Create the header
  var empty_header = $("<div></div>");
  empty_header.addClass('empty-header');
  empty_header.html("Drag WO below this text to create a new route...");
  empty_route.append(empty_header);

  // Create the draggable/sortable list
  var ul = $("<ul></ul>");
  ul.addClass('connect-to-me');
  ul.addClass('route-list');
  ul.addClass('ui-sortable-helpclass');
  ul.sortable({
    connectWith: 'ul.connect-to-me',
    helper: 'clone',
    receive: function(event, ui) {
      $.ajax({
        url: '/staff/get-leads/',
        type: 'GET',
        dataType: 'json',
        contentType: 'application/json',
        success: function(response) {
          var s = $("<select/>");
          s.attr("id", "lead_choice");
          $.each(response, function(i, lead){
            var o = $('<option/>', { 'value': lead.pk, 'text': lead.first_name + " " + lead.last_name });
            s.append(o);
          });
          $("#select_div").html("");
          var sc = $(ui.item).data("sch_item");
          var pos = 0;
          $("#select_div").data("sch_item", sc);
          $("#select_div").data("pos", pos);
          $("#select_div").append(s);

        }
      });
      $("#create_route").dialog("open");
    }
  });
  ul.attr("id", "empty_list");
  empty_route.append(ul);
  $("#routes").append(empty_route);
}

function create_new_route(lead, date, sch_item, pos) {
  if (lead == false){
    $.each($("#empty_list li"), function() {
      $(this).remove();
    });
    build_wo_list(date);
  }
  else {
    $.ajax({
      url: '/schedule/routes/create-route/',
      type: 'GET',
      dataType: 'json',
      data: {
        date: date,
        lead: lead
      },
      contentType: 'application/json',
      success: function(response){
        // Now that we know the position of the freshly dropped item, we record it on the server
        $.getJSON("/schedule/routes/create-route-item/", { pos: pos, sch_item: sch_item, route_ID: response, lead: lead }, function(json){
          $.each($("#empty_list li"), function() {
            $(this).data("rt_item", json.result);
            // Because each list element MUST have a unique ID, we assign a temporary ID to the newly dropped element
            var newID = sch_item + "_" + pos
            $(ui.item).attr("id", newID);
          });
        });
        $("#empty_list").remove();
        update_positions(response);
        build_routes(date);
      }
    });
  }
}

function build_routes(date) {
  // Builds all the routes for a given day, filling eahch
  // 'route-bin' div with all the scheduled items


  // The first thing we need to do is clean out the DIV that will hold all our routes.
  // As we go along, we may be rebuilding all these routes over and over and without 
  // doing a flush first, we'd be making duplicate routes. So, a quick clean:

  $("#routes").html('');

  // We start by getting all the routes for the day
  $.getJSON("/schedule/routes/get-routes/", { date: date}, function(d){
    $.each(d, function(key){
      var key = key
      // var div = $("<div></div>", {
      var div = $("<td nowrap></td>", {
        data: {
          bin: d[key].bin,
          lead: d[key].lead
        }
      });


      // Create a header div with the lead info 
      // (and anything else to put up in the header of the route)
      var div_head = $("<div></div>");
      div_head.addClass('route-header');
      //var title = "<table style='width: 100%'><tr><td align='center'><b>" + d[key].lead + "</b><br>" + d[key].vehicle + "<br><i>" + d[key].copilot + "</i></td></tr><tr><td align='center'><a href='/schedule/edit-route/" + d[key].bin + "/?next=" + window.location.pathname + "' id=r_edit_" + d[key].bin + ">Edit</a> <button class='del-route ui-state-error' id=r_" + d[key].bin + ">Del</button></td></tr></table>";
      var title = $("<table style='width: 100%'></table>");
      title.append("<tr><td align='center'><b>" + d[key].lead + "</b><br>" + d[key].vehicle + "<br><i>" + d[key].copilot + "</i></td></tr>")
      var lastRow = "<tr><td><a class='wo-button' href='/schedule/edit-route/" + d[key].bin + "/?next=" + window.location.pathname + "' id=r_edit_" + d[key].bin + ">Edit</a> "

      var url = window.location.pathname;
      lastRow += "<a href='/schedule/route-sort-by-route/" + d[key].bin + "/A/?next=" + url + "' class='wo-button-blue'>SA</a> "

      lastRow += "<a href='/schedule/route-sort-by-route/" + d[key].bin + "/D/?next=" + url + "' class='wo-button-green'>SD</a> "
      lastRow += "<button style='float: right' class='del-route ui-state-error' id=r_" + d[key].bin + ">Del</button> "
      lastRow += '</td></tr>'
      title.append(lastRow);
      div_head.append(title);

      // Give the div a unique ID (will be used later on)
      div.attr("id", "route_" + d[key].bin);

      // Tack on the Header div, onto the main route div
      div.append(div_head);
      div.addClass('route-bin');
      div.addClass('grid_3');

      // Create <ul> into which items will be added
      var ul = $("<ul></ul>");
      ul.attr("id", "route_list_" + d[key].bin);
      ul.sortable({
        placeholder: 'route-placeholder',
        forcePlaceholderSize: true,
        connectWith: 'ul.connect-to-me',
        helper: 'clone',
        receive: function(event, ui){
          // We grab the position the new element is being dropped into
          // so we can send that information back to the server as well as update all the client side
          // elements, to keep things in order.
          
          // Add a couple of important data values
          var pos = $(ui.item).index();
          var sch_item = $(ui.item).data("sch_item");
          $(ui.item).data("pos", pos);
          $(ui.item).data("sch_item", sch_item);

          // Now that we know the position of the freshly dropped item, we record it on the server
          $.getJSON("/schedule/routes/create-route-item/", { pos: pos, sch_item: sch_item, route_ID: d[key].bin }, function(json){
            $(ui.item).data("rt_item", json.result);
          });

          // Because each list element MUST have a unique ID, we assign a temporary ID to the newly dropped element
          var newID = sch_item + "_" + pos
          $(ui.item).attr("id", newID);

          update_positions(d[key].bin);
          update_subd_revenue(date);
        },
        stop: function(event, ui){
          update_positions(d[key].bin);
          update_subd_revenue(date);
        },
        update: function(event, ui) {
          update_positions(d[key].bin);
          update_subd_revenue(date);
        }
      });

      // Add a few classes to make it sortable & draggable
      // then append it to the route DIV
      ul.disableSelection();
      ul.addClass('route-list');
      ul.addClass('connect-to-me');
      ul.addClass('ui-sortable-helpclass');
      div.append(ul);
      // var t = $("<li>Placeholder</li>");
      // ul.append(t);


      // Gather up the route items from the server and tack them onto the correct route bin DIV
      // based on the route_item's "bin" value (bin == route ID)
        
      $.getJSON("/schedule/routes/get-route-items/", { date: date }, function(j){

        $.each(j, function(j_key){
          if (j[j_key].bin == d[key].bin) {
            var sch_item = j[j_key].sch_item
            var rt_item = j[j_key].rt_item
            var is_complete = j[j_key].isComplete
            var elem_id = "pos_" + j[j_key].pos
            var li = $("<li></li>", {
              data: {
                bin: j[j_key].bin,
                id: j[j_key].id,
                rt_item: j[j_key].rt_item,
                sch_item: j[j_key].sch_item,
                woID: j[j_key].woID,
                woType: j[j_key].woType,
                title: j[j_key].title,
                pos: j[j_key].pos,
                sysName: j[j_key].sysName,
                isComplete: j[j_key].isComplete
              }
            });
            li.attr('id', "pos_" + j[j_key].pos);
            li.addClass('wo-event');

            // li.qtip({
            var qtip_config = {
              content: {
                text: "Loading WO info...",
                ajax: {
                  url: "/schedule/get-wo-details/",
                  type: 'GET',
                  data: { 
                    woID: j[j_key].woID,
                    rt_item: j[j_key].rt_item,
                    sch_item: j[j_key].sch_item
                  },
                  dataType: 'json',
                  success: function(data, status) {
                    var content = "<table class='qtip-table'>"
                    content += "<center><b>" + data.sysName + "<br>" + data.sysAddy + ", " + data.sysCity + "<br>-- " + data.woTypeDescription + " --</b></center><hr>";
                    content += "<center>" + data.contact_type + ":" + data.contact_name + "<br>C: " + data.contact_cell + "</center><hr>";
                    content += "<tr><td width=25 class='qtip-label'>Problem:</td><td class='qtip-data'>" + data.problem + "</td></tr>";
                    content += "<tr><td class='qtip-label'>Workers Reqd:</td><td class='qtip-data'>" + data.numWorkers + "</td></tr>";
                    content += "<tr><td class='qtip-label'>Time Reqd:</td><td class='qtip-data'>" + data.numHours + "</td></tr>";
                      if (data.woType == 'B') {
                        content +="<tr><td class='qtip-label'>Time Frame:</td><td class='qtip-data'>";
                        if (data.postOctBD == true) {
                          content += "Post Oct 1";
                        }
                        else {
                          if (data.postSeptBD == true){
                            content += "Post Sept 20";
                          }
                          else {
                            content += "Post Sept 6";
                          }

                        }
                        content += "</td></tr>";
                        content +="<tr><td class='qtip-label'>Perm. BD Note:</td><td class='qtip-data'>" + data.permBDNote+ "</td></td>";
                      }
                      if (data.woType == 'U') {
                        content +="<tr><td class='qtip-label'>Perm. SU Note:</td><td class='qtip-data'>" + data.permSUNote + "</td></tr>";
                      }
                      if (data.schCons != "" && data.schCons != "null" && data.schCons != "none") {
                        content += "<tr><td class='qtip-label'>Sch Considerations:</td><td class='qtip-data'>" + data.schCons + "</td></tr>";
                      }
                      if (data.fieldSchCons) {
                        content += "<tr><td class='qtip-label'>Field Sch Considerations:</td><td class='qtip-data'>" + data.fieldSchCons + "</td></tr>";
                      }
                      content += "<tr><td class='qtip-label'>Must Do?</td><td class='qtip-data'>" + data.apt + "</td></tr>";
                      // For adding schedule item and route item data
                      content += "<div style='visibility: hidden'><span class='rt_item'>" + rt_item + "</span>";
                      content += "<span class='sch_item'>" + sch_item + "</span>";
                      content += "<span class='is_complete'>" + is_complete + "</span>";
                      content += "<span class='elem_id'>" + elem_id + "</span>";
                      content += "</table><br><br><hr>";
                      if(j[j_key].isComplete == false){
                          content += "<center>";
                          var url = window.location.pathname;
                          content += "<a id='qtip-link' href='/work-orders/edit-wo/" + data.woID + "/?next=" + url + "'>Edit WO</a> | ";
                          content += "<a id='qtip-link' href='/work-orders/view-details/" + data.woID + "/?next=" + url + "'>View WO</a>";
                     
                      }
                      this.set('content.text', content)
                  }
                }
              },
              hide: {
                event: false,
                inactive: 2000,
              },
              show: {
                event: 'mouseenter',
                solo: true
              }
            }

            var fieldSchConsIcon = $("<span style='float:right; padding-left:5px; padding-right:5px' class='del-route ui-state-error'> FS </span>");
            var infoBtn = $("<span style='float:right; padding-left:5px; padding-right:5px' class='del-route ui-state-error'></span>");
            var infoContent = ' ? '
            infoBtn.append(infoContent).qtip(qtip_config)

            var woT = j[j_key].woType;
            if(j[j_key].isComplete == true){
              li.addClass('wo-event-complete');
            }
            else{
                li.addClass(j[j_key].sch_class);
            }
            li.html('');

            var content = j[j_key].title;
            console.log(j[j_key].fieldSchCons)
            li.append(content);
            li.append(infoBtn)
            if (j[j_key].fieldSchCons) {
              li.append(fieldSchConsIcon)
            }
            ul.append(li);
          }
        });
      });

      $("#routes").append(div);
    });

    add_empty_route();
  });
}

function update_positions(bin_num) {
  // Traverse all list items in the given route, updating each 
  // item's position on the client side, and then on the server side
  //
  console.log('triggered...')
  $("#route_list_" + bin_num + " li").each(function(index, element) {
    var i = index
    var li = $(element);
    var rt_item = li.data("rt_item");

    $.ajax({
      async: false,
      type: 'GET',
      url: '/schedule/routes/update-route/',
      data: { bin: bin_num, rt_item: rt_item, pos: i },
      success: function(){
        li.data("pos", i);
        li.attr("id", "pos_" + i);
      }
    });

/*
    $.getJSON("/schedule/routes/update-route/", { bin: bin_num, rt_item: rt_item, pos: i}, function(json){
      li.data("pos", i);
      li.attr("id", "pos_" + i);
    });
    */
  });
}


function build_wo_list(date) {
  // BUilds the list of Divs on the left side of the Routes page
  // Only shows those items that HAVE been scheduled, but haven't been added to a route
  $("#wo-list").html('');
  $("#wo-list").addClass('connect-to-me');
  $("#wo-list").addClass('route-list');
  $("#wo-list").sortable({
    connectWith: 'ul.connect-to-me',
    placeholder: 'route-placeholder',
    forcePlaceholderSize: true,
    helper: 'clone',
    cursor: 'move',

  });
  $.getJSON("/schedule/routes/get-available-wos/", { date: date}, function(d){
    $.each(d, function(key){
      var li= $("<div></div>", {
        data: {
          id: d[key].id,
          sch_item: d[key].schItem,
          woID: d[key].woID,
          woType: d[key].woType,
          title: d[key].title,
          sysName: d[key].sysName,
          // backgroundColor: d[key].backgroundColor
        }
      });


      //li.qtip({
      var qtip_config = {
        content: {
          text: "Loading WO info...",
          ajax: {
            url: "/schedule/get-wo-details/",
            type: 'GET',
            data: { woID: d[key].woID },
            dataType: 'json', 
            success: function(data, status) {
              var content = "<table class='qtip-table'>"
              content += "<center><b>" + data.sysName + "<br>" + data.sysAddy + ", " + data.sysCity + "<br>-- " + data.woTypeDescription + " --</b></center><hr>";
              content += "<tr><td width=25 class='qtip-label'>Problem:</td><td class='qtip-data'>" + data.problem + "</td></tr>";
              content += "<tr><td class='qtip-label'>Workers Reqd:</td><td class='qtip-data'>" + data.numWorkers + "</td></tr>";
              if (data.numHours == "none") {
                content += "<tr><td class='qtip-label'>Hours Reqd:</td><td class='qtip-data'>Not Specified</td></tr>";
              }
              else {
                content += "<tr><td class='qtip-label'>Hours Reqd:</td><td class='qtip-data'>" + data.numHours + "</td></tr>";
              }
              if (data.woType == 'B') {
                content +="<tr><td class='qtip-label'>Perm. BD Note:</td><td class='qtip-data'>" + data.woType+ "</td></td>";
              }
              if (data.woType == 'U') {
                content +="<tr><td class='qtip-label'>Perm. SU Note:</td><td class='qtip-data'>" + data.permSUNote + "</td></tr>";
              }
              if (data.schCons != "" && data.schCons != "null" && data.schCons != "none") {
                content += "<tr><td class='qtip-label'>Sch Considerations:</td><td class='qtip-data'>" + data.schCons + "</td></tr>";
              }
              if (data.fieldSchCons != "" && data.fieldSchCons != "null" && data.fieldSchCons != "none") {
                content += "<tr><td class='qtip-label'>Field Sch Considerations:</td><td class='qtip-data'>" + data.fieldSchCons + "</td></tr>";
              }
              content += "<tr><td class='qtip-label'>Must Do?</td><td class='qtip-data'>" + data.apt + "</td></tr>";
              content += "</table><br><br><hr>";
              content += "<center>";
              var url = window.location.pathname;
              content += "<a id='qtip-link' href='/work-orders/edit-wo/" + data.woID + "/?next=" + url + "'>Edit WO</a> | ";
              content += "<a id='qtip-link' href='/work-orders/view-details/" + data.woID + "/?next=" + url + "'>View WO</a></center>";

              this.set('content.text', content);
            }
          }
        },
        show: {
          event: 'mouseenter',
          solo: true
        },
        hide: {
          event: false,
          inactive: 2000,
        },
        position: {
          at: "top center", 
          my: "bottom center"
        }
      }

      var fieldSchConsIcon = $("<span style='float:right; padding-left:5px; padding-right:5px' class='del-route ui-state-error'> FS </span>");
      var infoBtn = $("<span style='float:right; padding-left:5px; padding-right:5px' class='del-route ui-state-error'></span>");
      var infoContent = ' ? '
      infoBtn.append(infoContent).qtip(qtip_config)

      var content = d[key].title
      li.append(content) // .qtip(qtip_config);
      li.append(infoBtn)
      if (d[key].fieldSchCons) {
        li.append(fieldSchConsIcon)
      }
      li.addClass('wo-event');
      // var woT = d[key].woType;
      li.addClass(d[key].sch_class)
      /*
      if (d[key].schCons == true){
        li.addClass('sch-cons');
      }
      else if (woT == 'B') {
        if (d[key].postOctBD) {
          li.addClass('wo-event-bd-o1');
        }
        if (d[key].postSeptBD){
          li.addClass('wo-event-bd-s20');
        }
        else {
          li.addClass('wo-event-bd-s6');
        }
      }
      else {
        li.addClass('reg-wo');
      }
      */

      $("#wo-list").append(li);
    });
  });
}