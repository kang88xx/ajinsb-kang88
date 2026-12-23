$('.sub_location ul li span').click(function(){
	$(this).next('ul').slideToggle('fast');
	$(this).parents('ul').toggleClass('on');
});
$('.sub_location ul').mouseleave(function(){
	$(this).find('ul').slideUp('fast');
	$(this).removeClass('on');
});

function main_lnb_fix(){
	var position = $(window).scrollTop();
	if(position > 80){
		$("#hd_pc").addClass("header_fixed");
	}
	else if(position < 80){
		$("#hd_pc").removeClass("header_fixed");		
	}
	/*
	if(position > 60){
		$("#mobile_header").addClass("jbmFixed");
	}else if(position < 60){
		$("#mobile_header").removeClass("jbmFixed");
	}
	*/
}
$(document).ready(function() {
	main_lnb_fix();
});
$(window).scroll(function() {
	main_lnb_fix();
});

$('div.select_bo_cate a.sel').click(function () {if($(this).siblings('ul').css("display") == "none"){$(this).siblings('ul').animate({"height":"show"},300);} else {$(this).siblings('ul').animate({"height":"hide"},300);}});

function col_span(){
	var length_t = parseInt($(".p2_list table thead th:visible").length)
	console.log(length_t);
	$(".colspan_tot").attr('colspan', length_t - 2);
}
col_span();

$( window ).resize(function() {
	col_span();
});